"""Controlled synthetic V2V trajectories for turning-severity ablations.

Real DeepSense traces remain the headline claim.  These tracks let us *choose*
angular rate and brake severity so C2 (lag-1) vs predictive control can be
characterized as a function of dynamics rather than a single drive.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.typing import NDArray


def _wrap(az: NDArray[np.float64] | float) -> NDArray[np.float64] | float:
    return np.arctan2(np.sin(az), np.cos(az))


def generate_maneuver_trajectory(
    *,
    turn_rate_deg_s: float = 15.0,
    sample_rate_hz: float = 10.0,
    cruise_speed_mps: float = 15.0,
    range0_m: float = 40.0,
    lane_change_duration_s: float = 3.0,
    turn_duration_s: float = 4.0,
    seed: int = 2026,
) -> pd.DataFrame:
    """Cruise -> lane change -> cruise -> intersection turn -> cruise.

    Azimuth advances at ``turn_rate_deg_s`` during maneuver windows (physically
    stepped).  Range uses a **heuristic** radial update
    ``r += v * dt * cos(az) * 0.05 + noise`` — the ``0.05`` scale is *not*
    derived from true two-vehicle geometry; it intentionally under-drives
    range drift so AF/BER vs turn rate remain the scientific claim.
    """
    rng = np.random.default_rng(seed)
    dt = 1.0 / float(sample_rate_hz)
    omega = float(np.deg2rad(turn_rate_deg_s))

    segments = [
        ("cruise", 5.0, 0.0),
        ("lane_change", float(lane_change_duration_s), omega),
        ("cruise", 4.0, 0.0),
        ("turn", float(turn_duration_s), omega),
        ("cruise", 5.0, 0.0),
    ]
    times: list[float] = []
    ranges: list[float] = []
    vels: list[float] = []
    azs: list[float] = []

    t = 0.0
    r = float(range0_m)
    v = float(cruise_speed_mps)
    az = 0.05 * float(rng.standard_normal())
    for _name, dur, rate in segments:
        n = max(int(round(dur / dt)), 1)
        for _ in range(n):
            times.append(t)
            ranges.append(r)
            vels.append(v)
            azs.append(float(_wrap(az)))
            az = float(_wrap(az + rate * dt))
            # Heuristic radial scale (0.05): not true two-vehicle geometry.
            r = max(r + v * dt * np.cos(az) * 0.05 + 0.02 * float(rng.standard_normal()), 8.0)
            v = cruise_speed_mps + 0.3 * float(rng.standard_normal())
            t += dt

    return pd.DataFrame(
        {
            "sample_idx": np.arange(len(times), dtype=np.int64),
            "timestamp_s": np.asarray(times, dtype=np.float64),
            "distance_m": np.asarray(ranges, dtype=np.float64),
            "v_rel_mps": np.asarray(vels, dtype=np.float64),
            "azimuth_rad": np.asarray(azs, dtype=np.float64),
        }
    )


def generate_brake_trajectory(
    *,
    sample_rate_hz: float = 10.0,
    v0_mps: float = 20.0,
    v1_mps: float = 2.0,
    brake_duration_s: float = 2.0,
    range0_m: float = 50.0,
    seed: int = 2026,
) -> pd.DataFrame:
    """Straight-line track with a sudden deceleration (CV assumption break)."""
    rng = np.random.default_rng(seed)
    dt = 1.0 / float(sample_rate_hz)
    pre = 4.0
    post = 4.0
    n_pre = int(round(pre / dt))
    n_brake = max(int(round(brake_duration_s / dt)), 1)
    n_post = int(round(post / dt))

    times: list[float] = []
    ranges: list[float] = []
    vels: list[float] = []
    azs: list[float] = []
    t = 0.0
    r = float(range0_m)
    az = 0.0
    accel = (float(v1_mps) - float(v0_mps)) / max(brake_duration_s, dt)
    v = float(v0_mps)
    for i in range(n_pre + n_brake + n_post):
        times.append(t)
        ranges.append(r)
        vels.append(v)
        azs.append(az)
        if n_pre <= i < n_pre + n_brake:
            v = v + accel * dt
        elif i >= n_pre + n_brake:
            v = float(v1_mps) + 0.1 * float(rng.standard_normal())
        else:
            v = float(v0_mps) + 0.1 * float(rng.standard_normal())
        r = max(r + v * dt, 5.0)
        t += dt

    return pd.DataFrame(
        {
            "sample_idx": np.arange(len(times), dtype=np.int64),
            "timestamp_s": np.asarray(times, dtype=np.float64),
            "distance_m": np.asarray(ranges, dtype=np.float64),
            "v_rel_mps": np.asarray(vels, dtype=np.float64),
            "azimuth_rad": np.asarray(azs, dtype=np.float64),
        }
    )


def azimuth_rate_series(frame: pd.DataFrame) -> NDArray[np.float64]:
    """Absolute azimuth rate (rad/s) from an aggregated trajectory."""
    sorted_frame = frame.sort_values("timestamp_s").reset_index(drop=True)
    t = sorted_frame["timestamp_s"].to_numpy(dtype=np.float64)
    az = sorted_frame["azimuth_rad"].to_numpy(dtype=np.float64)
    if t.size < 2:
        return np.zeros(0, dtype=np.float64)
    dt = np.diff(t)
    dt = np.maximum(dt, 1e-6)
    daz = np.arctan2(np.sin(np.diff(az)), np.cos(np.diff(az)))
    return np.abs(daz / dt).astype(np.float64)
