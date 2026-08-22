"""Load DeepSense 6G MAT kinematics (range, speed, optional beam power)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.io import loadmat

from src.gps_aggregator import haversine_distance_m, relative_azimuth_rad


@dataclass
class DeepSenseKinematics:
    """Paired-unit kinematics extracted from a DeepSense scenario MAT file."""

    ranges_m: NDArray[np.float64]
    velocities_mps: NDArray[np.float64]
    timestamps_s: NDArray[np.float64]
    rx_power_lin: NDArray[np.float64] | None = None
    azimuth_rad: NDArray[np.float64] | None = None


def _parse_deepsense_timestamp(ts) -> float:
    """Parse a DeepSense clock string 'HH-MM-SS.ffffff' to seconds of the day."""
    if isinstance(ts, np.ndarray):
        ts = ts.item()
    if isinstance(ts, bytes):
        ts = ts.decode("utf-8")
    ts_str = str(ts).strip()
    try:
        h, m, s = ts_str.split("-")
        return float(h) * 3600.0 + float(m) * 60.0 + float(s)
    except ValueError:
        return 0.0


def _unwrap_midnight(t_sec: np.ndarray) -> np.ndarray:
    """Add 24 h after a midnight wrap so inter-frame dt stays positive."""
    wrap = np.cumsum(
        np.concatenate(([0.0], (np.diff(t_sec) < -12 * 3600).astype(np.float64)))
    )
    return t_sec + wrap * 86400.0


def _first_present(mat: dict, names: tuple[str, ...]) -> np.ndarray | None:
    for name in names:
        if name in mat:
            return np.asarray(mat[name]).reshape(-1)
    return None


def find_deepsense_mat(scenario_id: int, workspace_root: str | Path | None = None) -> Path | None:
    """Locate ``scenario{N}.mat`` in the repo, then under Downloads."""
    root = Path(workspace_root) if workspace_root is not None else Path(__file__).resolve().parent.parent
    downloads = Path.home() / "Downloads"
    n = int(scenario_id)
    candidates = [
        root / f"scenario {n}" / "part 1" / f"scenario{n}.mat",
        root / f"scenario {n}" / f"scenario{n}.mat",
        root / f"scenario{n}" / f"scenario{n}.mat",
        downloads / f"scenario {n}" / "part 1" / f"scenario{n}.mat",
        downloads / f"scenario {n}" / f"scenario{n}.mat",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def get_deepsense_kinematics(mat_path: str | Path) -> DeepSenseKinematics:
    """Extract range, velocity, timestamps, and optional beam-sweep power."""
    mat_path = Path(mat_path)
    print(f"Loading DeepSense data from: {mat_path}")
    mat = loadmat(str(mat_path))

    lat1 = mat["unit1_gps1_lat"].flatten()
    lon1 = mat["unit1_gps1_lon"].flatten()
    lat2 = mat["unit2_gps1_lat"].flatten()
    lon2 = mat["unit2_gps1_lon"].flatten()

    raw_ts = mat["timestamp"].flatten()
    timestamps = np.array(
        [_parse_deepsense_timestamp(ts) for ts in raw_ts], dtype=np.float64
    )
    timestamps = _unwrap_midnight(timestamps)
    print(f"Loaded {len(timestamps)} real-world frames.")

    ranges = haversine_distance_m(lat1, lon1, lat2, lon2)
    azimuth = relative_azimuth_rad(lat1, lon1, lat2, lon2)

    dt = np.diff(timestamps)
    dt[dt <= 0] = 1e-3
    velocities = np.insert(np.diff(ranges) / dt, 0, 0.0)
    if velocities.size > 1:
        velocities[0] = velocities[1]

    pwr = _first_present(
        mat,
        (
            "unit1_pwr1_max-pwr",
            "unit1_pwr1_max-pwr_v2",
            "unit1_pwr1_best-beam",
        ),
    )

    valid_mask = (ranges > 5.0) & (np.abs(velocities) < 41.0)
    kin = DeepSenseKinematics(
        ranges_m=ranges[valid_mask],
        velocities_mps=velocities[valid_mask],
        timestamps_s=timestamps[valid_mask],
        rx_power_lin=None if pwr is None else pwr[valid_mask].astype(np.float64),
        azimuth_rad=azimuth[valid_mask].astype(np.float64),
    )
    print(f"Valid frames after filtering: {len(kin.ranges_m)}")
    return kin


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    mat_file = find_deepsense_mat(38, root) or find_deepsense_mat(36, root)
    if mat_file is not None and mat_file.exists():
        kin = get_deepsense_kinematics(mat_file)
        print(f"Average Range: {np.mean(kin.ranges_m):.2f} m")
        print(f"Average Relative Speed: {np.mean(np.abs(kin.velocities_mps)):.2f} m/s")
        print(f"Range span: {np.min(kin.ranges_m):.2f} to {np.max(kin.ranges_m):.2f} m")
        if kin.rx_power_lin is not None:
            print(f"Beam power (linear) median: {np.median(kin.rx_power_lin):.4g}")
    else:
        print("MAT file not found. Place scenario36.mat / scenario38.mat in the repo.")
