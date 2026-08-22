"""Residual ("hybrid") GPS predictor: linear CTR baseline + learned GRU correction.

## Why this exists

On held-out Scenario 39 the standalone GRU (src/ml_predictor.py) still loses
to both lag-1 and the plain linear constant-turn-rate (CTR) baseline, even
after the sin/cos azimuth encoding fix (Phase 4 headline table: GRU C4 AF
-3.44 dB vs. linear CTR C4 AF -0.04 dB, essentially tied with lag-1's
-0.03 dB). The most likely remaining reason is *not* architecture capacity
-- it's that the GRU is asked to learn the entire R/v/azimuth extrapolation
mapping from just two trajectories (Scenarios 36+38), while a two-line
constant-turn-rate formula already captures most of that mapping's
structure for free (no data needed at all).

Standard fix for "a strong hand-built baseline exists and a small dataset
prevents a network from rediscovering it": don't ask the network to learn
the whole state, ask it to learn the *residual* on top of the baseline.

    linear_hat  = linear_CTR(history, horizon)          # closed form, no training
    residual    = GRU(history, horizon)                 # learned correction
    final_hat   = linear_hat + residual

This has two concrete advantages for this exact dataset:
  1. If the CTR model is already near-optimal (as the Phase 4 table
     suggests for most of Scenario 39), the network can simply learn to
     output ~0 and the hybrid trivially matches the linear baseline instead
     of the -3.44 dB collapse the from-scratch GRU currently produces.
  2. If there is a real nonlinear correction the CTR model is missing
     (e.g. accelerating turns the constant-turn-rate assumption
     under-models), the network only has to learn *that* residual --
     typically smaller-magnitude and more stationary across trajectories
     than the raw signal -- which is an easier target for 2-trajectory
     training data than the raw state.

This is additive: it does not replace src/ml_predictor.py or
src/gps_predictor.py, and does not touch Phase 1-3. It gives Phase 4 a
third controller option (alongside "gru" and "linear") to try before
concluding the negative result is final.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

from src.data_generator import N_FEATURES, N_TARGETS
from src.gps_predictor import PredictionResult, prediction_from_state, wrap_angle_rad
from src.ml_predictor import (
    FEATURE_DIM,
    HORIZON_REF_S,
    MultiTaskGPSPredictor,
    apply_normalizer,
    feature_normalizer,
    _configure_torch_runtime,
    _torch,
)

RATE_WINDOW_DEFAULT = 5


def _torch_mod():
    return _torch()


def linear_ctr_baseline_batch(
    features: NDArray[np.float64],
    horizons_s: NDArray[np.float64],
    *,
    rate_window: int = RATE_WINDOW_DEFAULT,
    gps_dt_s: float = 1.0 / 10.0,
) -> NDArray[np.float64]:
    """Vectorized linear constant-turn-rate baseline over a batch of windows.

    ``features``: (N, W, 5) = [R, v, sin_az, cos_az, dv] (raw, NOT
    normalized -- pass the same arrays that go into ``windows_from_arrays``,
    before ``apply_normalizer``).
    ``horizons_s``: (N,) forecast horizon per sample.

    Returns baseline targets (N, 4) = [R_hat, v_hat, sin_az_hat, cos_az_hat],
    matching the ``TARGET_NAMES`` layout in ``src.data_generator`` so it can
    be subtracted from / added back to true targets directly.

    Mirrors ``src.gps_predictor.LinearExtrapolationPredictor`` (same
    ``rate_window``, same wrap-aware finite-difference rate), but vectorized
    over a whole training batch instead of run incrementally sample-by-
    sample, and assumes uniform nominal GPS spacing within each window
    (consistent with how the causal windows are built in
    ``src.data_generator.windows_from_arrays``).
    """
    x = np.asarray(features, dtype=np.float64)
    h = np.asarray(horizons_s, dtype=np.float64)
    rw = max(int(rate_window), 2)
    w = x.shape[1]
    rw = min(rw, w)

    r = x[:, :, 0]
    v = x[:, :, 1]
    sin_az = x[:, :, 2]
    cos_az = x[:, :, 3]
    az = np.arctan2(sin_az, cos_az)

    r_tail = r[:, -rw:]
    v_tail = v[:, -rw:]
    az_tail = az[:, -rw:]

    r_last = r_tail[:, -1]
    v_last = v_tail[:, -1]
    az_last = az_tail[:, -1]

    dt = float(gps_dt_s)
    if rw >= 2:
        d_az = np.arctan2(np.sin(np.diff(az_tail, axis=1)), np.cos(np.diff(az_tail, axis=1)))
        omega = np.mean(d_az / dt, axis=1)
        accel = np.mean(np.diff(v_tail, axis=1) / dt, axis=1)
    else:
        omega = np.zeros(x.shape[0], dtype=np.float64)
        accel = np.zeros(x.shape[0], dtype=np.float64)

    r_hat = r_last + v_last * h + 0.5 * accel * h * h
    v_hat = v_last + accel * h
    az_hat = np.arctan2(np.sin(az_last + omega * h), np.cos(az_last + omega * h))
    return np.stack([r_hat, v_hat, np.sin(az_hat), np.cos(az_hat)], axis=1)


def residual_loss(mean, target_residual):
    """Plain MSE on the residual (no unit-norm term: a residual is not
    itself required to sit on the unit circle, only ``baseline + residual``
    reconstructed post-hoc needs to make sense as sin/cos, and that's
    softly true because the residual is expected to be small when the
    linear baseline is already close).
    """
    torch = _torch_mod()
    mse_r = torch.mean((mean[:, 0] - target_residual[:, 0]) ** 2)
    mse_v = torch.mean((mean[:, 1] - target_residual[:, 1]) ** 2)
    mse_az = torch.mean(
        (mean[:, 2] - target_residual[:, 2]) ** 2 + (mean[:, 3] - target_residual[:, 3]) ** 2
    )
    total = mse_r + mse_v + mse_az
    return total, {
        "mse_range_resid": float(mse_r.item()),
        "mse_vel_resid": float(mse_v.item()),
        "mse_az_resid": float(mse_az.item()),
    }


def train_hybrid_residual_gru(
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
    rate_window: int = RATE_WINDOW_DEFAULT,
    gps_dt_s: float = 1.0 / 10.0,
) -> tuple[MultiTaskGPSPredictor, dict[str, Any]]:
    """Train a GRU to predict the residual on top of the linear CTR baseline.

    Same input/output shapes as ``train_multitask_gru`` in
    ``src.ml_predictor`` (features (N, W, 5), targets (N, 4)) so it is a
    drop-in alternative in ``scripts/train_gps_predictor.py`` -- only the
    training target changes (residual instead of raw state) and the loss
    (plain MSE, no unit-norm penalty).
    """
    if features.shape[-1] != FEATURE_DIM or features.shape[-1] != N_FEATURES:
        raise ValueError(f"Expected feature width {FEATURE_DIM}, got {features.shape[-1]}.")
    if targets.shape[-1] != N_TARGETS:
        raise ValueError(f"Expected target width {N_TARGETS}, got {targets.shape[-1]}.")

    torch = _torch_mod()
    torch.manual_seed(int(seed))
    np.random.seed(int(seed))

    if horizons_s is None:
        h = np.full(features.shape[0], horizon_ref_s, dtype=np.float64)
    else:
        h = np.asarray(horizons_s, dtype=np.float64)

    baseline = linear_ctr_baseline_batch(features, h, rate_window=rate_window, gps_dt_s=gps_dt_s)
    residual_target = np.asarray(targets, dtype=np.float64) - baseline

    mu, sd = feature_normalizer(features)
    x = apply_normalizer(features, mu, sd)
    y = residual_target
    finite = np.isfinite(x).all(axis=(1, 2)) & np.isfinite(y).all(axis=1) & np.isfinite(h)
    if not bool(finite.all()):
        x, y, h = x[finite], y[finite], h[finite]

    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    _configure_torch_runtime(torch, device)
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
        vh = (
            np.full(val_features.shape[0], horizon_ref_s, dtype=np.float64)
            if val_horizons_s is None
            else np.asarray(val_horizons_s, dtype=np.float64)
        )
        val_baseline = linear_ctr_baseline_batch(
            val_features, vh, rate_window=rate_window, gps_dt_s=gps_dt_s
        )
        val_residual_target = np.asarray(val_targets, dtype=np.float64) - val_baseline
        n_val = min(int(val_features.shape[0]), 2048)
        xv = torch.from_numpy(
            np.ascontiguousarray(apply_normalizer(val_features[:n_val], mu, sd), dtype=np.float32)
        ).to(device)
        yv = torch.from_numpy(
            np.ascontiguousarray(val_residual_target[:n_val], dtype=np.float32)
        ).to(device)
        hv = torch.from_numpy(np.ascontiguousarray(vh[:n_val], dtype=np.float32)).to(device)

    for epoch in range(int(epochs)):
        perm_np = np.random.permutation(n)
        epoch_loss = 0.0
        n_batches = 0
        for start in range(0, n, bs):
            sl = perm_np[start : start + bs]
            mean, _logvar = model.forward(x_t[sl], h_t[sl])
            loss, _parts = residual_loss(mean, y_t[sl])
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
                mean_v, _lv = model.forward(xv, hv)
                vloss, _parts = residual_loss(mean_v, yv)
            row["val_loss"] = float(vloss.item())
            model.train(True)
        print(
            f"  [hybrid] epoch {int(epoch)+1}/{int(epochs)} loss={row['loss']:.5f}"
            + (f" val={row['val_loss']:.5f}" if "val_loss" in row else ""),
            flush=True,
        )
        history.append(row)

    meta = {
        "feature_mean": mu.tolist(),
        "feature_std": sd.tolist(),
        "hidden_size": hidden_size,
        "n_layers": 2,
        "input_dim": FEATURE_DIM,
        "target_dim": N_TARGETS,
        "epochs": epochs,
        "history": history,
        "n_train": int(n),
        "horizon_conditioned": True,
        "horizon_ref_s": float(horizon_ref_s),
        "azimuth_encoding": "sincos",
        # Distinguishes this checkpoint from a raw-target ml_predictor.py
        # checkpoint: the network output must be added to a linear CTR
        # baseline, not used directly as the state estimate.
        "predictor_kind": "hybrid_residual_ctr",
        "rate_window": int(rate_window),
        "gps_dt_s": float(gps_dt_s),
    }
    model.eval()
    return model, meta


def evaluate_hybrid_predictions(
    model: MultiTaskGPSPredictor,
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    meta: dict[str, Any],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    device: str | None = None,
) -> dict[str, float]:
    """Same metric definitions as ``src.ml_predictor.evaluate_predictions``,
    but adds the linear baseline back to the network's residual output
    before scoring, and reports the linear-only baseline alongside for a
    direct apples-to-apples comparison in the same call.
    """
    torch = _torch_mod()
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    mu = np.asarray(meta["feature_mean"], dtype=np.float64)
    sd = np.asarray(meta["feature_std"], dtype=np.float64)
    href = float(meta.get("horizon_ref_s", HORIZON_REF_S))
    h = (
        np.full(features.shape[0], href, dtype=np.float64)
        if horizons_s is None
        else np.asarray(horizons_s, dtype=np.float64)
    )
    rate_window = int(meta.get("rate_window", RATE_WINDOW_DEFAULT))
    gps_dt_s = float(meta.get("gps_dt_s", 1.0 / 10.0))
    baseline = linear_ctr_baseline_batch(features, h, rate_window=rate_window, gps_dt_s=gps_dt_s)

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
            hb = torch.from_numpy(np.ascontiguousarray(h[sl], dtype=np.float32)).to(device)
            mean, _lv = model.forward(xb, hb)
            chunks.append(mean.detach().cpu().numpy())
    residual_hat = np.concatenate(chunks, axis=0) if chunks else np.zeros((0, N_TARGETS), dtype=np.float32)
    pred = baseline + residual_hat

    def _score(p: NDArray[np.float64]) -> dict[str, float]:
        r_rmse = float(np.sqrt(np.mean((p[:, 0] - targets[:, 0]) ** 2)))
        v_rmse = float(np.sqrt(np.mean((p[:, 1] - targets[:, 1]) ** 2)))
        az_pred = np.arctan2(p[:, 2], p[:, 3])
        az_true = np.arctan2(targets[:, 2], targets[:, 3])
        az_err = np.arctan2(np.sin(az_pred - az_true), np.cos(az_pred - az_true))
        az_rmse_deg = float(np.sqrt(np.mean(az_err**2)) * 180.0 / np.pi)
        return {"range_rmse_m": r_rmse, "velocity_rmse_mps": v_rmse, "azimuth_rmse_deg": az_rmse_deg}

    out = {f"hybrid_{k}": v for k, v in _score(pred).items()}
    out.update({f"linear_only_{k}": v for k, v in _score(baseline).items()})
    out["n"] = float(targets.shape[0])
    return out


class HybridKinematicPredictor:
    """Drop-in ``ingest``/``predict_horizon`` wrapper: linear CTR baseline
    plus a learned GRU residual correction, matching the
    :class:`~src.ml_predictor.MLKinematicPredictor` interface so it can be
    swapped into Phase 4 (``scripts/run_phase4_campaign.py``) as a third
    controller alongside ``"gru"`` and ``"linear"``.
    """

    def __init__(
        self,
        carrier_hz: float,
        model: MultiTaskGPSPredictor,
        meta: dict[str, Any],
        *,
        history_len: int = 30,
        rate_window: int = RATE_WINDOW_DEFAULT,
        device: str | None = None,
    ) -> None:
        torch = _torch_mod()
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        if meta.get("predictor_kind") != "hybrid_residual_ctr":
            raise ValueError(
                "This checkpoint was not trained with "
                "train_hybrid_residual_gru; its output is a raw state "
                "estimate, not a residual, and adding a linear baseline to "
                "it would double-count the kinematics."
            )
        self.carrier_hz = float(carrier_hz)
        self.model = model.to(device).eval()
        self.meta = meta
        self.device = device
        self.history_len = max(int(history_len), 2)
        self.rate_window = max(int(rate_window), 2)
        self.mu = np.asarray(meta["feature_mean"], dtype=np.float64)
        self.sd = np.asarray(meta["feature_std"], dtype=np.float64)
        self.gps_dt_s = float(meta.get("gps_dt_s", 1.0 / 10.0))
        self.history: deque[tuple[float, float, float, float]] = deque(maxlen=self.history_len)

    @classmethod
    def from_path(
        cls,
        carrier_hz: float,
        path: str | Path,
        *,
        history_len: int = 30,
        device: str | None = None,
    ) -> "HybridKinematicPredictor":
        from src.ml_predictor import load_checkpoint

        model, meta = load_checkpoint(path, device=device)
        return cls(
            carrier_hz,
            model,
            meta,
            history_len=history_len,
            rate_window=int(meta.get("rate_window", RATE_WINDOW_DEFAULT)),
            device=device,
        )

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
        return prediction_from_state(self.carrier_hz, r + v * float(horizon_s), v, horizon_s, az)

    def _window_and_baseline(self, horizon_s: float):
        if len(self.history) < self.history_len:
            return None, None
        rows = list(self.history)
        r = np.array([p[1] for p in rows], dtype=np.float64)
        v = np.array([p[2] for p in rows], dtype=np.float64)
        az = np.array([p[3] for p in rows], dtype=np.float64)
        dv = np.zeros(self.history_len, dtype=np.float64)
        dv[1:] = np.diff(v)
        sin_az, cos_az = np.sin(az), np.cos(az)
        feat = np.stack([r, v, sin_az, cos_az, dv], axis=1)[None, ...]
        baseline = linear_ctr_baseline_batch(
            feat, np.array([horizon_s], dtype=np.float64),
            rate_window=self.rate_window, gps_dt_s=self.gps_dt_s,
        )
        return feat, baseline

    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        feat, baseline = self._window_and_baseline(horizon_s)
        if feat is None:
            return self._fallback(horizon_s)
        torch = _torch_mod()
        x = apply_normalizer(feat, self.mu, self.sd)
        xb = torch.tensor(x, dtype=torch.float32, device=self.device)
        hb = torch.tensor([float(horizon_s)], dtype=torch.float32, device=self.device)
        with torch.no_grad():
            mean, logvar = self.model.forward(xb, hb)
        residual = mean[0].cpu().numpy()
        pred = baseline[0] + residual
        r_hat, v_hat, sin_hat, cos_hat = (float(p) for p in pred)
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
