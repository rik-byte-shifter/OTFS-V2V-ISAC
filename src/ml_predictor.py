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
import os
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


def _configure_torch_runtime(torch_mod: Any, device: str) -> None:
    """CPU thread caps / matmul settings.  Safe to call more than once."""
    try:
        torch_mod.set_float32_matmul_precision("high")
    except (AttributeError, RuntimeError):
        pass
    if not str(device).startswith("cuda"):
        n_cpu = min(os.cpu_count() or 4, 8)
        # Intra-op threads for the GRU.  Cap at 8: using every logical core
        # oversubscribed the 2x64 network and the previous run was killed mid-epoch.
        try:
            torch_mod.set_num_threads(max(1, n_cpu))
        except RuntimeError:
            pass


def checkpoint_is_sincos(path: str | Path) -> bool:
    """True if ``path`` is a saved horizon-conditioned sin/cos-azimuth checkpoint."""
    ckpt = Path(path)
    meta_path = ckpt.with_suffix(".json")
    if not ckpt.exists() or not meta_path.exists():
        return False
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return bool(meta.get("horizon_conditioned")) and meta.get("azimuth_encoding") == "sincos"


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
        "mse_range": float(mse_r.item()),
        "mse_vel": float(mse_v.item()),
        "mse_az_sincos": float(mse_az.item()),
        "unit_norm_penalty": float(unit_norm_penalty.item()),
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
    val_max_samples: int = 2048,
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
    finite = np.isfinite(x).all(axis=(1, 2)) & np.isfinite(y).all(axis=1) & np.isfinite(h)
    if not bool(finite.all()):
        x, y, h = x[finite], y[finite], h[finite]
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    _configure_torch_runtime(torch, device)
    # One host->device copy for the whole set; per-batch ``torch.tensor(...)``
    # was the dominant overhead on CPU (previous 25-epoch runs took hours).
    x_t = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32)).to(device)
    y_t = torch.from_numpy(np.ascontiguousarray(y, dtype=np.float32)).to(device)
    h_t = torch.from_numpy(np.ascontiguousarray(h, dtype=np.float32)).to(device)
    model = MultiTaskGPSPredictor(hidden_size=hidden_size, horizon_ref_s=horizon_ref_s).to(device)
    model.train(True)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    n = int(x_t.shape[0])
    bs = max(int(batch_size), 1)
    history: list[dict[str, float]] = []
    xv = yv = hv = None
    if val_features is not None and val_targets is not None and val_features.size:
        n_val = min(int(val_features.shape[0]), max(int(val_max_samples), 1))
        xv = torch.from_numpy(
            np.ascontiguousarray(apply_normalizer(val_features[:n_val], mu, sd), dtype=np.float32)
        ).to(device)
        yv = torch.from_numpy(np.ascontiguousarray(val_targets[:n_val], dtype=np.float32)).to(device)
        if val_horizons_s is None:
            hv = torch.full((xv.shape[0],), horizon_ref_s, dtype=torch.float32, device=device)
        else:
            hv = torch.from_numpy(
                np.ascontiguousarray(val_horizons_s[:n_val], dtype=np.float32)
            ).to(device)
    for epoch in range(int(epochs)):
        perm_np = np.random.permutation(n)
        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, n, bs):
            sl = perm_np[start : start + bs]
            mean, logvar = model.forward(x_t[sl], h_t[sl])
            loss, _parts = multitask_loss(mean, logvar, y_t[sl])
            if not torch.isfinite(loss):
                continue
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            epoch_loss += float(loss.item())
            n_batches += 1
        row = {"epoch": float(epoch + 1), "loss": epoch_loss / max(n_batches, 1)}
        if xv is not None and yv is not None and hv is not None:
            model.eval()
            with torch.inference_mode():
                mean_v, logvar_v = model.forward(xv, hv)
                vloss, parts = multitask_loss(mean_v, logvar_v, yv)
            row["val_loss"] = float(vloss.item())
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
    href = float(meta.get("horizon_ref_s", HORIZON_REF_S))
    n = int(features.shape[0])
    chunks: list[Any] = []
    batch = 4096
    _configure_torch_runtime(torch, device)
    with torch.inference_mode():
        for start in range(0, n, batch):
            sl = slice(start, min(start + batch, n))
            xb = torch.from_numpy(
                np.ascontiguousarray(apply_normalizer(features[sl], mu, sd), dtype=np.float32)
            ).to(device)
            if horizons_s is None:
                hb = torch.full((xb.shape[0],), href, dtype=torch.float32, device=device)
            else:
                hb = torch.from_numpy(
                    np.ascontiguousarray(horizons_s[sl], dtype=np.float32)
                ).to(device)
            mean, _lv = model.forward(xb, hb)
            chunks.append(mean.detach().cpu().numpy())
    pred = np.concatenate(chunks, axis=0) if chunks else np.zeros((0, TARGET_DIM), dtype=np.float32)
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
        self._mu_t = torch.as_tensor(self.mu, dtype=torch.float32, device=device)
        self._sd_t = torch.as_tensor(self.sd, dtype=torch.float32, device=device)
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
        rows = np.asarray(self.history, dtype=np.float64)
        r = rows[:, 1]
        v = rows[:, 2]
        az = rows[:, 3]
        dv = np.empty(self.history_len, dtype=np.float64)
        dv[0] = 0.0
        dv[1:] = np.diff(v)
        # --- CHANGED: azimuth column split into sin/cos to match the
        #     FEATURE_DIM=5 layout the network was trained on.
        return np.stack([r, v, np.sin(az), np.cos(az), dv], axis=1)

    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        feat = self._window_features()
        if feat is None:
            return self._fallback(horizon_s)
        torch = _torch()
        xb = torch.as_tensor(feat, dtype=torch.float32, device=self.device).unsqueeze(0)
        xb = (xb - self._mu_t) / self._sd_t
        hb = torch.as_tensor([float(horizon_s)], dtype=torch.float32, device=self.device)
        with torch.inference_mode():
            mean, logvar = self.model.forward(xb, hb)
        r_hat = float(mean[0, 0].item())
        v_hat = float(mean[0, 1].item())
        sin_hat = float(mean[0, 2].item())
        cos_hat = float(mean[0, 3].item())
        # --- CHANGED: reconstruct the wrapped azimuth from the two learned
        #     unit-circle components instead of reading a raw-angle head.
        az_hat = wrap_angle_rad(float(np.arctan2(sin_hat, cos_hat)))
        lv = logvar[0].detach().cpu().numpy()
        stds = np.sqrt(np.exp(np.clip(lv, -10.0, 10.0)))
        return prediction_from_state(
            self.carrier_hz,
            r_hat,
            v_hat,
            float(horizon_s),
            az_hat,
            azimuth_std_rad=float(stds[2]),
            range_std_m=float(stds[0]),
        )
