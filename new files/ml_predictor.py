"""Multi-task GRU GPS forecaster and drop-in ``ingest`` / ``predict_horizon`` wrapper.

The network maps a causal history of ``[R, v, sin(azimuth), cos(azimuth), Δv]``
plus an explicit horizon scalar to ``(R, v, sin(azimuth), cos(azimuth))``.
Channel physics is never trained here; the wrapper only emits a
:class:`~src.gps_predictor.PredictionResult`.

CHANGE (performance fix): azimuth used to be a single raw-radian regression
target with a wrapped-Huber loss (``head_az`` -> 1 scalar).  That forces the
network to represent a circular quantity as an unbounded linear output and
implicitly learn the -pi/pi wraparound, which is a well-known failure mode
for periodic regression and is the most likely cause of the large azimuth
error / array-factor collapse seen in the Phase 4 GRU ablation.  Azimuth is
now represented as a 2-D (sin, cos) point on the unit circle in both the
input features and the two output heads (``head_az_sin``, ``head_az_cos``),
trained with plain MSE.  The wrapped angle is reconstructed via ``atan2``
only at the point of use (prediction / evaluation), never inside the loss.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from src.gps_predictor import PredictionResult, prediction_from_state, wrap_angle_rad

# --- CHANGED: 5 input features (R, v, sin_az, cos_az, dv).
FEATURE_DIM = 5
# --- CHANGED: 4 regression outputs (R, v, sin_az, cos_az); azimuth itself
#     is reconstructed post-hoc, not learned directly.
TARGET_DIM = 4
HORIZON_REF_S = 0.1


def _torch():
    import torch

    return torch


class MultiTaskGPSPredictor:
    """2-layer GRU (hidden 64) with horizon-conditioned range / vel / sin-az / cos-az heads."""

    def __init__(
        self,
        input_dim: int = FEATURE_DIM,
        hidden_size: int = 64,
        n_layers: int = 2,
        *,
        horizon_ref_s: float = HORIZON_REF_S,
    ) -> None:
        torch = _torch()
        import torch.nn as nn

        self.input_dim = int(input_dim)
        self.hidden_size = int(hidden_size)
        self.n_layers = int(n_layers)
        self.horizon_ref_s = float(horizon_ref_s)
        self.head_in = self.hidden_size + 1
        self.gru = nn.GRU(
            self.input_dim,
            self.hidden_size,
            num_layers=self.n_layers,
            batch_first=True,
        )
        self.head_range = nn.Linear(self.head_in, 1)
        self.head_vel = nn.Linear(self.head_in, 1)
        # --- CHANGED: two linear heads for the unit-circle azimuth encoding
        #     instead of one raw-angle head.
        self.head_az_sin = nn.Linear(self.head_in, 1)
        self.head_az_cos = nn.Linear(self.head_in, 1)
        # Aleatoric log-variance heads: range, velocity, and a single shared
        # azimuth uncertainty (on the circle, not per sin/cos component).
        self.head_logvar = nn.Linear(self.head_in, 3)
        self._module = nn.ModuleDict(
            {
                "gru": self.gru,
                "head_range": self.head_range,
                "head_vel": self.head_vel,
                "head_az_sin": self.head_az_sin,
                "head_az_cos": self.head_az_cos,
                "head_logvar": self.head_logvar,
            }
        )

    def to(self, device: Any) -> "MultiTaskGPSPredictor":
        self._module.to(device)
        return self

    def train(self, mode: bool = True) -> "MultiTaskGPSPredictor":
        self._module.train(mode)
        return self

    def eval(self) -> "MultiTaskGPSPredictor":
        self._module.eval()
        return self

    def parameters(self):
        return self._module.parameters()

    def state_dict(self) -> dict[str, Any]:
        return self._module.state_dict()

    def load_state_dict(self, state: dict[str, Any]) -> None:
        self._module.load_state_dict(state)

    def forward(self, x, horizon_s):
        """``x``: (B, T, 5), ``horizon_s``: (B,) -> means (B, 4), logvars (B, 3).

        ``mean`` columns are ``[range, velocity, sin_az, cos_az]``.
        ``logvar`` columns are ``[range, velocity, azimuth]``.
        """
        torch = _torch()
        out, _h = self.gru(x)
        h_last = out[:, -1, :]
        if not torch.is_tensor(horizon_s):
            horizon_s = torch.as_tensor(horizon_s, dtype=h_last.dtype, device=h_last.device)
        horizon_s = horizon_s.reshape(-1, 1).to(dtype=h_last.dtype, device=h_last.device)
        horizon_s = torch.clamp(horizon_s, min=1e-3, max=1.0)
        h_cond = torch.cat([h_last, horizon_s / self.horizon_ref_s], dim=1)
        mean = torch.cat(
            [
                self.head_range(h_cond),
                self.head_vel(h_cond),
                self.head_az_sin(h_cond),
                self.head_az_cos(h_cond),
            ],
            dim=1,
        )
        logvar = self.head_logvar(h_cond)
        return mean, logvar


def multitask_loss(
    mean,
    logvar,
    target,
    *,
    range_w: float = 1.0,
    vel_w: float = 1.0,
    az_w: float = 1.0,
    unit_norm_w: float = 0.05,
):
    """CHANGED: azimuth loss is now plain MSE on (sin, cos) components instead
    of a wrapped-Huber loss on a raw-angle scalar.  A small unit-norm penalty
    keeps (sin_hat, cos_hat) close to the unit circle so ``atan2`` reconstruction
    stays well-conditioned (a network is not otherwise constrained to output
    sin^2 + cos^2 == 1).
    """
    torch = _torch()
    logvar = torch.clamp(logvar, -8.0, 8.0)
    mse_r = torch.mean((mean[:, 0] - target[:, 0]) ** 2)
    mse_v = torch.mean((mean[:, 1] - target[:, 1]) ** 2)
    sin_hat, cos_hat = mean[:, 2], mean[:, 3]
    sin_t, cos_t = target[:, 2], target[:, 3]
    mse_az = torch.mean((sin_hat - sin_t) ** 2 + (cos_hat - cos_t) ** 2)
    unit_norm_penalty = torch.mean((sin_hat**2 + cos_hat**2 - 1.0) ** 2)
    nll = 0.5 * (
        ((mean[:, 0] - target[:, 0]) ** 2) * torch.exp(-logvar[:, 0])
        + logvar[:, 0]
        + ((mean[:, 1] - target[:, 1]) ** 2) * torch.exp(-logvar[:, 1])
        + logvar[:, 1]
    ).mean()
    nll = torch.nan_to_num(nll, nan=0.0, posinf=0.0, neginf=0.0)
    total = (
        range_w * mse_r
        + vel_w * mse_v
        + az_w * mse_az
        + unit_norm_w * unit_norm_penalty
        + 0.05 * nll
    )
    return total, {
        "mse_range": float(mse_r.detach().cpu()),
        "mse_vel": float(mse_v.detach().cpu()),
        "mse_az_sincos": float(mse_az.detach().cpu()),
        "unit_norm_penalty": float(unit_norm_penalty.detach().cpu()),
    }


def feature_normalizer(features: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Per-channel mean/std over (batch, time).

    NOTE: sin/cos feature columns are already bounded to [-1, 1] and roughly
    zero-mean over a full loop, so normalizing them is harmless but not very
    impactful; range/velocity/dv are the columns that actually need it.
    """
    mu = features.reshape(-1, features.shape[-1]).mean(axis=0)
    sd = features.reshape(-1, features.shape[-1]).std(axis=0)
    sd = np.maximum(sd, 1e-6)
    return mu.astype(np.float64), sd.astype(np.float64)


def apply_normalizer(
    features: NDArray[np.float64],
    mu: NDArray[np.float64],
    sd: NDArray[np.float64],
) -> NDArray[np.float64]:
    return (features - mu) / sd


def train_multitask_gru(
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    val_features: NDArray[np.float64] | None = None,
    val_targets: NDArray[np.float64] | None = None,
    val_horizons_s: NDArray[np.float64] | None = None,
    epochs: int = 40,
    batch_size: int = 128,
    lr: float = 5e-4,
    hidden_size: int = 64,
    seed: int = 2026,
    device: str | None = None,
    horizon_ref_s: float = HORIZON_REF_S,
) -> tuple[MultiTaskGPSPredictor, dict[str, Any]]:
    """Fit the horizon-conditioned GRU.  Returns model + training meta.

    ``features`` must have last-dim ``FEATURE_DIM`` (5) and ``targets`` must
    have last-dim ``TARGET_DIM`` (4) under the sin/cos azimuth encoding.
    """
    if features.shape[-1] != FEATURE_DIM:
        raise ValueError(
            f"Expected feature width {FEATURE_DIM} (R,v,sin_az,cos_az,dv), "
            f"got {features.shape[-1]}. Rebuild windows with the updated "
            "src.data_generator."
        )
    if targets.shape[-1] != TARGET_DIM:
        raise ValueError(
            f"Expected target width {TARGET_DIM} (R,v,sin_az,cos_az), "
            f"got {targets.shape[-1]}. Rebuild windows with the updated "
            "src.data_generator."
        )
    torch = _torch()
    torch.manual_seed(int(seed))
    np.random.seed(int(seed))
    mu, sd = feature_normalizer(features)
    x = apply_normalizer(features, mu, sd)
    y = np.asarray(targets, dtype=np.float64)
    if horizons_s is None:
        h = np.full(x.shape[0], horizon_ref_s, dtype=np.float64)
    else:
        h = np.asarray(horizons_s, dtype=np.float64)
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    model = MultiTaskGPSPredictor(hidden_size=hidden_size, horizon_ref_s=horizon_ref_s).to(device)
    model.train(True)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    n = x.shape[0]
    history: list[dict[str, float]] = []
    for epoch in range(int(epochs)):
        perm = np.random.permutation(n)
        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, n, int(batch_size)):
            sl = perm[start : start + int(batch_size)]
            xb = torch.tensor(x[sl], dtype=torch.float32, device=device)
            yb = torch.tensor(y[sl], dtype=torch.float32, device=device)
            hb = torch.tensor(h[sl], dtype=torch.float32, device=device)
            if not torch.isfinite(xb).all() or not torch.isfinite(yb).all() or not torch.isfinite(hb).all():
                continue
            mean, logvar = model.forward(xb, hb)
            loss, _parts = multitask_loss(mean, logvar, yb)
            if not torch.isfinite(loss):
                continue
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            epoch_loss += float(loss.detach().cpu())
            n_batches += 1
        row = {"epoch": float(epoch + 1), "loss": epoch_loss / max(n_batches, 1)}
        if val_features is not None and val_targets is not None and val_features.size:
            model.eval()
            with torch.no_grad():
                n_val = min(int(val_features.shape[0]), 4096)
                xv = torch.tensor(
                    apply_normalizer(val_features[:n_val], mu, sd),
                    dtype=torch.float32,
                    device=device,
                )
                yv = torch.tensor(val_targets[:n_val], dtype=torch.float32, device=device)
                if val_horizons_s is None:
                    hv = torch.full((xv.shape[0],), horizon_ref_s, dtype=torch.float32, device=device)
                else:
                    hv = torch.tensor(val_horizons_s[:n_val], dtype=torch.float32, device=device)
                mean_v, logvar_v = model.forward(xv, hv)
                vloss, parts = multitask_loss(mean_v, logvar_v, yv)
            row["val_loss"] = float(vloss.cpu())
            row.update({f"val_{k}": v for k, v in parts.items()})
            model.train(True)
        print(
            f"  epoch {int(epoch)+1}/{int(epochs)} loss={row['loss']:.4f}"
            + (f" val={row['val_loss']:.4f}" if "val_loss" in row else ""),
            flush=True,
        )
        history.append(row)
    meta = {
        "feature_mean": mu.tolist(),
        "feature_std": sd.tolist(),
        "hidden_size": hidden_size,
        "n_layers": 2,
        "input_dim": FEATURE_DIM,
        "target_dim": TARGET_DIM,
        "epochs": epochs,
        "history": history,
        "n_train": int(n),
        "horizon_conditioned": True,
        "horizon_ref_s": float(horizon_ref_s),
        # CHANGED: marks checkpoints trained with the new encoding so stale
        # raw-angle checkpoints cannot be silently loaded and misinterpreted.
        "azimuth_encoding": "sincos",
    }
    model.eval()
    return model, meta


def save_checkpoint(
    path: str | Path,
    model: MultiTaskGPSPredictor,
    meta: dict[str, Any],
) -> Path:
    torch = _torch()
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "state_dict": model.state_dict(),
        "meta": meta,
    }
    torch.save(payload, out)
    json_path = out.with_suffix(".json")
    slim = {k: v for k, v in meta.items() if k != "history"}
    slim["final_history"] = meta.get("history", [])[-1:]
    json_path.write_text(json.dumps(slim, indent=2), encoding="utf-8")
    return out


def load_checkpoint(
    path: str | Path,
    *,
    device: str | None = None,
) -> tuple[MultiTaskGPSPredictor, dict[str, Any]]:
    torch = _torch()
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    try:
        payload = torch.load(path, map_location=device, weights_only=False)
    except TypeError:
        payload = torch.load(path, map_location=device)
    meta = payload["meta"]
    if not meta.get("horizon_conditioned", False):
        raise ValueError(
            f"Checkpoint {path} is not horizon-conditioned; retrain with "
            "scripts.train_gps_predictor after the horizon fix."
        )
    # --- CHANGED: refuse to silently load a pre-sincos-fix checkpoint into
    #     the new two-head azimuth architecture (shapes would mismatch on
    #     load_state_dict anyway, but this gives an actionable error).
    if meta.get("azimuth_encoding") != "sincos":
        raise ValueError(
            f"Checkpoint {path} was trained with the old raw-angle azimuth "
            "encoding. Retrain with the updated src.ml_predictor / "
            "src.data_generator (sin/cos azimuth fix) via "
            "scripts.train_gps_predictor."
        )
    model = MultiTaskGPSPredictor(
        input_dim=int(meta.get("input_dim", FEATURE_DIM)),
        hidden_size=int(meta.get("hidden_size", 64)),
        n_layers=int(meta.get("n_layers", 2)),
        horizon_ref_s=float(meta.get("horizon_ref_s", HORIZON_REF_S)),
    ).to(device)
    model.load_state_dict(payload["state_dict"])
    model.eval()
    return model, meta


def evaluate_predictions(
    model: MultiTaskGPSPredictor,
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    meta: dict[str, Any],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    device: str | None = None,
) -> dict[str, float]:
    torch = _torch()
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    mu = np.asarray(meta["feature_mean"], dtype=np.float64)
    sd = np.asarray(meta["feature_std"], dtype=np.float64)
    xb = torch.tensor(apply_normalizer(features, mu, sd), dtype=torch.float32, device=device)
    href = float(meta.get("horizon_ref_s", HORIZON_REF_S))
    if horizons_s is None:
        hb = torch.full((xb.shape[0],), href, dtype=torch.float32, device=device)
    else:
        hb = torch.tensor(horizons_s, dtype=torch.float32, device=device)
    with torch.no_grad():
        mean, _lv = model.forward(xb, hb)
    pred = mean.cpu().numpy()
    r_rmse = float(np.sqrt(np.mean((pred[:, 0] - targets[:, 0]) ** 2)))
    v_rmse = float(np.sqrt(np.mean((pred[:, 1] - targets[:, 1]) ** 2)))
    # --- CHANGED: reconstruct wrapped azimuth from predicted/target (sin, cos)
    #     via atan2 before computing the circular RMSE, instead of comparing
    #     raw-angle regression outputs directly.
    az_pred = np.arctan2(pred[:, 2], pred[:, 3])
    az_true = np.arctan2(targets[:, 2], targets[:, 3])
    az_err = np.arctan2(np.sin(az_pred - az_true), np.cos(az_pred - az_true))
    az_rmse_deg = float(np.sqrt(np.mean(az_err**2)) * 180.0 / np.pi)
    return {
        "range_rmse_m": r_rmse,
        "velocity_rmse_mps": v_rmse,
        "azimuth_rmse_deg": az_rmse_deg,
        "n": float(targets.shape[0]),
    }


class MLKinematicPredictor:
    """Drop-in for :class:`~src.gps_predictor.GPSVelocityPredictor` using a trained GRU."""

    def __init__(
        self,
        carrier_hz: float,
        model: MultiTaskGPSPredictor,
        meta: dict[str, Any],
        *,
        history_len: int = 30,
        device: str | None = None,
    ) -> None:
        torch = _torch()
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.carrier_hz = float(carrier_hz)
        self.model = model.to(device).eval()
        self.meta = meta
        self.device = device
        self.history_len = max(int(history_len), 2)
        self.mu = np.asarray(meta["feature_mean"], dtype=np.float64)
        self.sd = np.asarray(meta["feature_std"], dtype=np.float64)
        # --- CHANGED: history tuples now (t, r, v, az) as before -- azimuth is
        #     still stored *raw* here for convenience (fallback/debugging);
        #     it is converted to sin/cos only when building the feature
        #     window fed to the network.
        self.history: deque[tuple[float, float, float, float]] = deque(maxlen=self.history_len)

    @classmethod
    def from_path(
        cls,
        carrier_hz: float,
        path: str | Path,
        *,
        history_len: int = 30,
        device: str | None = None,
    ) -> "MLKinematicPredictor":
        model, meta = load_checkpoint(path, device=device)
        return cls(carrier_hz, model, meta, history_len=history_len, device=device)

    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        az = wrap_angle_rad(0.0 if azimuth_rad is None else azimuth_rad)
        self.history.append((float(timestamp_s), float(range_m), float(velocity_mps), az))

    def _fallback(self, horizon_s: float) -> PredictionResult:
        if not self.history:
            return prediction_from_state(self.carrier_hz, 0.0, 0.0, horizon_s, 0.0)
        _t, r, v, az = self.history[-1]
        return prediction_from_state(
            self.carrier_hz,
            r + v * float(horizon_s),
            v,
            horizon_s,
            az,
        )

    def _window_features(self) -> NDArray[np.float64] | None:
        if len(self.history) < self.history_len:
            return None
        rows = list(self.history)
        r = np.array([p[1] for p in rows], dtype=np.float64)
        v = np.array([p[2] for p in rows], dtype=np.float64)
        az = np.array([p[3] for p in rows], dtype=np.float64)
        dv = np.zeros(self.history_len, dtype=np.float64)
        dv[1:] = np.diff(v)
        # --- CHANGED: azimuth column split into sin/cos to match the
        #     FEATURE_DIM=5 layout the network was trained on.
        sin_az = np.sin(az)
        cos_az = np.cos(az)
        return np.stack([r, v, sin_az, cos_az, dv], axis=1)

    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        feat = self._window_features()
        if feat is None:
            return self._fallback(horizon_s)
        torch = _torch()
        x = apply_normalizer(feat[None, ...], self.mu, self.sd)
        xb = torch.tensor(x, dtype=torch.float32, device=self.device)
        hb = torch.tensor([float(horizon_s)], dtype=torch.float32, device=self.device)
        with torch.no_grad():
            mean, logvar = self.model.forward(xb, hb)
        r_hat, v_hat, sin_hat, cos_hat = (float(v) for v in mean[0].cpu().numpy())
        # --- CHANGED: reconstruct the wrapped azimuth from the two learned
        #     unit-circle components instead of reading a raw-angle head.
        az_hat = wrap_angle_rad(float(np.arctan2(sin_hat, cos_hat)))
        stds = np.sqrt(np.exp(np.clip(logvar[0].cpu().numpy(), -10.0, 10.0)))
        return prediction_from_state(
            self.carrier_hz,
            r_hat,
            v_hat,
            float(horizon_s),
            az_hat,
            azimuth_std_rad=float(stds[2]),
            range_std_m=float(stds[0]),
        )
