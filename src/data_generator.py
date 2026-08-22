"""Causal GPS sliding windows for supervised kinematic forecasting.

Each sample uses only past GPS (frames ``[i-W, i)``) to label a future
frame.  Features are ``[R, v_rel, sin(azimuth), cos(azimuth), Δv_rel]``.
Targets are ``[R, v_rel, sin(azimuth), cos(azimuth)]`` at the future frame.

CHANGE (performance fix, see technical-report discussion): azimuth is a
circular quantity.  Feeding/predicting it as a raw radian value forces the
network to implicitly learn the -pi/pi wraparound and destabilizes
extrapolation near the branch cut.  Both the *feature* and the *target* now
carry azimuth as (sin, cos) instead of the raw angle.  The raw angle is only
reconstructed at the very edge (inference / evaluation) via ``atan2``.

Multi-horizon training emits labels at 1x, 2x, and 3x the GPS period so the
network can learn horizon dependence.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

from src.gps_predictor import wrap_angle_rad

# --- CHANGED: 5 input features (R, v, sin_az, cos_az, dv); 4 targets
#     (R, v, sin_az, cos_az).  Raw "azimuth_rad" columns are gone from both.
FEATURE_NAMES: tuple[str, ...] = (
    "range_m",
    "v_rel_mps",
    "sin_azimuth",
    "cos_azimuth",
    "dv_mps",
)
TARGET_NAMES: tuple[str, ...] = (
    "range_m",
    "v_rel_mps",
    "sin_azimuth",
    "cos_azimuth",
)
N_FEATURES = len(FEATURE_NAMES)  # 5
N_TARGETS = len(TARGET_NAMES)  # 4

DEFAULT_HORIZON_STEPS: tuple[int, ...] = (1, 2, 3)


def wrap_azimuth_series(azimuth_rad: NDArray[np.float64]) -> NDArray[np.float64]:
    """Wrap a 1-D azimuth array to (-pi, pi]."""
    az = np.asarray(azimuth_rad, dtype=np.float64)
    return np.arctan2(np.sin(az), np.cos(az)).astype(np.float64)


def azimuth_to_sincos(azimuth_rad: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Decompose an azimuth array into (sin, cos) components.

    This is the encoding fix: sin/cos is continuous across the -pi/pi
    branch cut, so a network trained on it does not need to learn the
    wraparound discontinuity implicitly.
    """
    az = wrap_azimuth_series(azimuth_rad)
    return np.sin(az).astype(np.float64), np.cos(az).astype(np.float64)


def sincos_to_azimuth(sin_az: float, cos_az: float) -> float:
    """Reconstruct a wrapped azimuth (radians) from (sin, cos) components.

    Used only at the inference/evaluation boundary -- never as a training
    target itself, to avoid reintroducing the discontinuity into the loss.
    """
    return wrap_angle_rad(float(np.arctan2(float(sin_az), float(cos_az))))


def windows_from_arrays(
    ranges_m: NDArray[np.float64],
    velocities_mps: NDArray[np.float64],
    azimuths_rad: NDArray[np.float64],
    *,
    window: int = 30,
    horizon_steps: tuple[int, ...] = DEFAULT_HORIZON_STEPS,
    timestamps_s: NDArray[np.float64] | None = None,
    gps_rate_hz: float = 10.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Build causal (X, y, target_index, horizons_s) windows.

    ``X[k]`` uses samples ``[i-W, i)`` and ``y[k]`` is sample ``i + H - 1`` for
    each horizon step ``H`` in ``horizon_steps`` (``H=1`` is one-step ahead).

    ``X`` has shape ``(n, window, 5)``: ``[R, v, sin(az), cos(az), dv]``.
    ``y`` has shape ``(n, 4)``: ``[R, v, sin(az), cos(az)]``.
    """
    r = np.asarray(ranges_m, dtype=np.float64).reshape(-1)
    v = np.asarray(velocities_mps, dtype=np.float64).reshape(-1)
    sin_az, cos_az = azimuth_to_sincos(azimuths_rad)
    n = int(r.size)
    w = max(int(window), 2)
    steps = tuple(int(h) for h in horizon_steps if int(h) >= 1)
    if not steps:
        steps = (1,)
    max_h = max(steps)
    n_h = len(steps)
    dt_nom = 1.0 / max(float(gps_rate_hz), 1e-6)
    t = None if timestamps_s is None else np.asarray(timestamps_s, dtype=np.float64).reshape(-1)

    empty_x = np.zeros((0, w, N_FEATURES), dtype=np.float64)
    empty_y = np.zeros((0, N_TARGETS), dtype=np.float64)
    empty_i = np.zeros(0, dtype=np.int64)
    empty_h = np.zeros(0, dtype=np.float64)
    if n <= w + max_h - 1:
        return empty_x, empty_y, empty_i, empty_h

    # Vectorized causal windows.  Order matches the old Python loop:
    # for i in [w, n-max_h], for h in steps  ->  target index i+h-1.
    n_hist = n - w - max_h + 1
    r_win = sliding_window_view(r, w)[:n_hist]
    v_win = sliding_window_view(v, w)[:n_hist]
    sin_win = sliding_window_view(sin_az, w)[:n_hist]
    cos_win = sliding_window_view(cos_az, w)[:n_hist]
    dv = np.empty_like(v_win)
    dv[:, 0] = 0.0
    dv[:, 1:] = np.diff(v_win, axis=1)
    feat = np.stack([r_win, v_win, sin_win, cos_win, dv], axis=-1)
    xs = np.repeat(feat, n_h, axis=0)

    i_arr = np.arange(w, n - max_h + 1, dtype=np.int64)
    h_arr = np.asarray(steps, dtype=np.int64)
    i_rep = np.repeat(i_arr, n_h)
    h_rep = np.tile(h_arr, n_hist)
    j = i_rep + h_rep - 1
    ys = np.stack([r[j], v[j], sin_az[j], cos_az[j]], axis=1)

    nom = h_rep.astype(np.float64) * dt_nom
    if t is not None and t.size >= n:
        gap = t[j] - t[i_rep - 1]
        ok = (0.5 * nom <= gap) & (gap <= np.maximum(3.0 * nom, 1.0))
        horizons = np.where(ok, gap, nom)
    else:
        horizons = nom
    return xs, ys, j.astype(np.int64, copy=False), horizons.astype(np.float64, copy=False)


def windows_from_trajectory(
    frame: pd.DataFrame,
    *,
    window: int = 30,
    horizon_steps: tuple[int, ...] = DEFAULT_HORIZON_STEPS,
    gps_rate_hz: float = 10.0,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Windows from an aggregated GPS DataFrame."""
    sorted_frame = frame.sort_values("timestamp_s").reset_index(drop=True)
    r = sorted_frame["distance_m"].to_numpy(dtype=np.float64)
    v = sorted_frame["v_rel_mps"].to_numpy(dtype=np.float64)
    if "azimuth_rad" in sorted_frame.columns:
        az = sorted_frame["azimuth_rad"].to_numpy(dtype=np.float64)
    else:
        az = np.zeros_like(r)
    t = sorted_frame["timestamp_s"].to_numpy(dtype=np.float64)
    return windows_from_arrays(
        r,
        v,
        az,
        window=window,
        horizon_steps=horizon_steps,
        timestamps_s=t,
        gps_rate_hz=gps_rate_hz,
    )


def save_windows_npz(
    path: str | Path,
    features: NDArray[np.float64],
    targets: NDArray[np.float64],
    target_index: NDArray[np.int64],
    *,
    horizons_s: NDArray[np.float64] | None = None,
    scenario_name: str = "",
    window: int = 30,
) -> Path:
    """Persist a window dataset.  Never writes future labels into ``features``."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if horizons_s is None:
        horizons_s = np.full(features.shape[0], 0.1, dtype=np.float64)
    np.savez_compressed(
        out,
        features=np.asarray(features, dtype=np.float64),
        targets=np.asarray(targets, dtype=np.float64),
        target_index=np.asarray(target_index, dtype=np.int64),
        horizons=np.asarray(horizons_s, dtype=np.float64),
        scenario_name=np.asarray(scenario_name),
        window=np.int64(window),
        feature_names=np.asarray(FEATURE_NAMES),
        target_names=np.asarray(TARGET_NAMES),
        azimuth_encoding=np.asarray("sincos"),
    )
    return out


def load_windows_npz(
    path: str | Path,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Load ``features``, ``targets``, ``target_index``, ``horizons`` from an ``.npz`` dump.

    NOTE: any ``.npz`` cache written by the *old* (raw-angle) generator has
    features of width 4 and targets of width 3.  Those caches are stale
    under the new encoding and must be rebuilt (delete ``data/ml/*.npz`` and
    rerun ``scripts.build_gps_windows`` / the training script, which will
    regenerate them from the trajectory HDF5 files).  A width mismatch is
    caught here rather than silently misfeeding the model.
    """
    with np.load(path, allow_pickle=False) as data:
        features = np.asarray(data["features"], dtype=np.float64)
        targets = np.asarray(data["targets"], dtype=np.float64)
        target_index = np.asarray(data["target_index"], dtype=np.int64)
        if "horizons" in data.files:
            horizons = np.asarray(data["horizons"], dtype=np.float64)
        else:
            horizons = np.full(features.shape[0], 0.1, dtype=np.float64)
    if features.ndim == 3 and features.shape[-1] != N_FEATURES:
        raise ValueError(
            f"{path}: cached features have width {features.shape[-1]}, "
            f"expected {N_FEATURES} (sin/cos azimuth encoding). "
            "Delete this .npz and rebuild with scripts.build_gps_windows."
        )
    if targets.ndim == 2 and targets.shape[-1] != N_TARGETS:
        raise ValueError(
            f"{path}: cached targets have width {targets.shape[-1]}, "
            f"expected {N_TARGETS} (sin/cos azimuth encoding). "
            "Delete this .npz and rebuild with scripts.build_gps_windows."
        )
    return features, targets, target_index, horizons


def assert_causal_windows(
    features: NDArray[np.float64],
    target_index: NDArray[np.int64],
    window: int,
) -> None:
    """Raise if any target index falls inside its own feature window."""
    w = int(window)
    if features.ndim < 2 or int(features.shape[1]) != w:
        raise AssertionError(f"Expected window length {w}, got {features.shape[1] if features.ndim >= 2 else features.shape}")
    too_early = np.asarray(target_index, dtype=np.int64) < w
    if np.any(too_early):
        k = int(np.flatnonzero(too_early)[0])
        raise AssertionError(f"Window {k}: target {int(target_index[k])} too early for window {w}")


def wrap_angle_rad_alias(angle_rad: float) -> float:
    """Re-export for callers that import wrap from this module."""
    return wrap_angle_rad(angle_rad)
