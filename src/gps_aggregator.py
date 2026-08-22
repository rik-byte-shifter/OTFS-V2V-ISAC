"""Aggregate DeepSense GPS text logs into compact trajectory tables.

The raw scenario folders contain one GPS sample per text file.  Each file stores
latitude and longitude on two lines, while the filename encodes the sample index
and timestamp:

    gps_{index}_{HH-MM-SS.ffffff}.txt

This module converts the raw per-file logs into a tidy per-scenario table with
paired unit-1 / unit-2 kinematics suitable for predictive DFRC experiments.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

import numpy as np
import pandas as pd

_GPS_NAME_RE = re.compile(
    r"gps_(?P<sample_idx>\d+)_(?P<hh>\d{2})-(?P<mm>\d{2})-(?P<ss>\d{2}\.\d+)\.txt$"
)
_EARTH_RADIUS_M = 6_371_000.0


def parse_gps_filename(path: Path) -> tuple[int, float]:
    """Return ``(sample_index, timestamp_seconds)`` parsed from a GPS filename."""
    match = _GPS_NAME_RE.match(path.name)
    if match is None:
        raise ValueError(f"Unexpected GPS filename format: {path.name}")
    sample_idx = int(match.group("sample_idx"))
    hh = float(match.group("hh"))
    mm = float(match.group("mm"))
    ss = float(match.group("ss"))
    return sample_idx, hh * 3600.0 + mm * 60.0 + ss


def unwrap_midnight(timestamps_s: np.ndarray) -> np.ndarray:
    """Add 24 hours after a midnight wrap so ``dt`` remains positive."""
    if timestamps_s.size == 0:
        return timestamps_s.astype(np.float64, copy=True)
    wraps = np.concatenate(([0.0], (np.diff(timestamps_s) < -12.0 * 3600.0).astype(np.float64)))
    return timestamps_s + np.cumsum(wraps) * 86400.0


def haversine_distance_m(
    lat1_deg: np.ndarray,
    lon1_deg: np.ndarray,
    lat2_deg: np.ndarray,
    lon2_deg: np.ndarray,
) -> np.ndarray:
    """Vectorized Haversine range between paired WGS-84 points."""
    phi1 = np.radians(lat1_deg)
    phi2 = np.radians(lat2_deg)
    dphi = np.radians(lat2_deg - lat1_deg)
    dlon = np.radians(lon2_deg - lon1_deg)
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlon / 2.0) ** 2
    return 2.0 * _EARTH_RADIUS_M * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a))


def relative_azimuth_rad(
    lat1_deg: np.ndarray,
    lon1_deg: np.ndarray,
    lat2_deg: np.ndarray,
    lon2_deg: np.ndarray,
) -> np.ndarray:
    """Approximate local azimuth from unit 1 to unit 2 in radians."""
    lat_mid = np.radians((lat1_deg + lat2_deg) / 2.0)
    dy = np.radians(lat2_deg - lat1_deg) * _EARTH_RADIUS_M
    dx = np.radians(lon2_deg - lon1_deg) * _EARTH_RADIUS_M * np.cos(lat_mid)
    return np.arctan2(dy, dx)


def compute_radial_velocity_mps(distance_m: np.ndarray, timestamp_s: np.ndarray) -> np.ndarray:
    """Estimate relative radial velocity from finite differences of range."""
    if distance_m.size == 0:
        return np.zeros(0, dtype=np.float64)
    if distance_m.size == 1:
        return np.zeros(1, dtype=np.float64)
    dt = np.diff(timestamp_s)
    dt[dt <= 0.0] = 1e-3
    dr = np.diff(distance_m)
    vel = dr / dt
    return np.insert(vel, 0, vel[0]).astype(np.float64, copy=False)


@dataclass(frozen=True)
class ScenarioAggregation:
    """Output of a raw GPS aggregation pass."""

    scenario_name: str
    frame: pd.DataFrame


class GPSAggregator:
    """Aggregate raw GPS text logs for a single DeepSense scenario."""

    def __init__(self, root: str | Path, tolerance_sec: float = 0.05) -> None:
        self.root = Path(root)
        self.tolerance_sec = float(tolerance_sec)

    def _read_unit_folder(self, folder: Path, unit_label: str) -> pd.DataFrame:
        rows: list[dict[str, float | int]] = []
        for path in sorted(folder.glob("gps_*.txt")):
            try:
                sample_idx, timestamp_s = parse_gps_filename(path)
                with path.open("r", encoding="utf-8") as handle:
                    values = [line.strip() for line in handle if line.strip()]
                if len(values) < 2:
                    continue
                rows.append(
                    {
                        "sample_idx": sample_idx,
                        "timestamp_s": timestamp_s,
                        f"lat_{unit_label}": float(values[0]),
                        f"lon_{unit_label}": float(values[1]),
                    }
                )
            except (OSError, ValueError):
                continue
        if not rows:
            raise FileNotFoundError(f"No valid GPS files found under {folder}")
        frame = pd.DataFrame(rows).sort_values(["sample_idx", "timestamp_s"]).reset_index(drop=True)
        frame["timestamp_s"] = unwrap_midnight(frame["timestamp_s"].to_numpy(dtype=np.float64))
        return frame

    def _pair_by_nearest_timestamp(self, unit1: pd.DataFrame, unit2: pd.DataFrame) -> pd.DataFrame:
        """Pair each unit-1 sample with the nearest unit-2 timestamp."""
        left = unit1.sort_values("timestamp_s").reset_index(drop=True)
        right = unit2.sort_values("timestamp_s").reset_index(drop=True)
        merged = pd.merge_asof(
            left,
            right,
            on="timestamp_s",
            direction="nearest",
            tolerance=self.tolerance_sec,
            suffixes=("_u1", "_u2"),
        )
        required = ["sample_idx_u2", "lat_u2", "lon_u2"]
        merged = merged.dropna(subset=required).reset_index(drop=True)
        if merged.empty:
            return merged
        merged["sample_idx_u2"] = merged["sample_idx_u2"].astype(np.int64)
        return merged

    def _pair_by_sample_order(self, unit1: pd.DataFrame, unit2: pd.DataFrame) -> pd.DataFrame:
        """Fallback pairing when timestamps drift too much for tolerant matching."""
        n = min(len(unit1), len(unit2))
        if n == 0:
            return pd.DataFrame()
        left = unit1.iloc[:n].reset_index(drop=True).rename(
            columns={"sample_idx": "sample_idx_u1", "timestamp_s": "timestamp_s_u1"}
        )
        right = unit2.iloc[:n].reset_index(drop=True).rename(
            columns={"sample_idx": "sample_idx_u2", "timestamp_s": "timestamp_s_u2"}
        )
        merged = pd.concat([left, right], axis=1)
        merged["timestamp_s"] = (
            merged["timestamp_s_u1"].to_numpy(dtype=np.float64)
            + merged["timestamp_s_u2"].to_numpy(dtype=np.float64)
        ) / 2.0
        return merged

    def _pair_units(self, unit1: pd.DataFrame, unit2: pd.DataFrame) -> pd.DataFrame:
        """Try tolerant timestamp pairing first, then sample-order fallback."""
        merged = self._pair_by_nearest_timestamp(unit1, unit2)
        if not merged.empty:
            return merged
        return self._pair_by_sample_order(unit1, unit2)

    def aggregate_scenario(self, scenario_dir: str | Path, scenario_name: str | None = None) -> ScenarioAggregation:
        """Aggregate unit-1 and unit-2 GPS text logs into one trajectory frame."""
        scenario_path = Path(scenario_dir)
        if not scenario_path.is_absolute():
            scenario_path = self.root / scenario_path
        if scenario_name is None:
            scenario_name = scenario_path.name

        unit1 = self._read_unit_folder(scenario_path / "unit1" / "gps1", "u1")
        unit2 = self._read_unit_folder(scenario_path / "unit2" / "gps1", "u2")
        merged = self._pair_units(unit1, unit2)
        if merged.empty:
            out = pd.DataFrame(
                columns=[
                    "sample_idx",
                    "timestamp_s",
                    "lat_u1",
                    "lon_u1",
                    "lat_u2",
                    "lon_u2",
                    "distance_m",
                    "v_rel_mps",
                    "azimuth_rad",
                ]
            )
            return ScenarioAggregation(scenario_name=scenario_name, frame=out)

        if "sample_idx_u1" in merged.columns:
            sample_idx = merged["sample_idx_u1"].to_numpy(dtype=np.int64)
        elif "sample_idx" in merged.columns:
            sample_idx = merged["sample_idx"].to_numpy(dtype=np.int64)
        else:
            sample_idx = np.arange(len(merged), dtype=np.int64)

        if "timestamp_s_u1" in merged.columns:
            timestamp_s = merged["timestamp_s"].to_numpy(dtype=np.float64)
        else:
            timestamp_s = merged["timestamp_s"].to_numpy(dtype=np.float64)

        distance_m = haversine_distance_m(
            merged["lat_u1"].to_numpy(dtype=np.float64),
            merged["lon_u1"].to_numpy(dtype=np.float64),
            merged["lat_u2"].to_numpy(dtype=np.float64),
            merged["lon_u2"].to_numpy(dtype=np.float64),
        )
        azimuth_rad = relative_azimuth_rad(
            merged["lat_u1"].to_numpy(dtype=np.float64),
            merged["lon_u1"].to_numpy(dtype=np.float64),
            merged["lat_u2"].to_numpy(dtype=np.float64),
            merged["lon_u2"].to_numpy(dtype=np.float64),
        )
        velocity_mps = compute_radial_velocity_mps(
            distance_m,
            merged["timestamp_s"].to_numpy(dtype=np.float64),
        )

        out = pd.DataFrame(
            {
                "sample_idx": sample_idx,
                "timestamp_s": timestamp_s,
                "lat_u1": merged["lat_u1"].astype(np.float64),
                "lon_u1": merged["lon_u1"].astype(np.float64),
                "lat_u2": merged["lat_u2"].astype(np.float64),
                "lon_u2": merged["lon_u2"].astype(np.float64),
                "distance_m": distance_m.astype(np.float64),
                "v_rel_mps": velocity_mps.astype(np.float64),
                "azimuth_rad": azimuth_rad.astype(np.float64),
            }
        )
        return ScenarioAggregation(scenario_name=scenario_name, frame=out)

    def save_hdf5(self, aggregation: ScenarioAggregation, output_path: str | Path) -> Path:
        """Persist an aggregated scenario as an HDF5 table."""
        out_path = Path(output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        aggregation.frame.to_hdf(out_path, key="trajectory", mode="w")
        return out_path


def _looks_like_gps_root(path: Path) -> bool:
    """True when ``path`` already contains ``unit1/gps1`` and ``unit2/gps1``."""
    return (path / "unit1" / "gps1").is_dir() and (path / "unit2" / "gps1").is_dir()


def _find_gps_root_under(path: Path) -> Path | None:
    """Return ``path`` or a child that contains paired unit GPS folders."""
    if _looks_like_gps_root(path):
        return path
    if not path.is_dir():
        return None
    for child in sorted(path.iterdir()):
        if child.is_dir() and _looks_like_gps_root(child):
            return child
    return None


def _infer_workspace_root(start: Path) -> Path | None:
    probe = start.resolve()
    for _ in range(6):
        if (probe / "src").is_dir() and (probe / "main.py").is_file():
            return probe
        if probe.parent == probe:
            break
        probe = probe.parent
    return None


def _locate_gps_zip(mapped_path: Path) -> Path | None:
    """Find the ``*_gps.zip`` archive for a mapped scenario path."""
    # Mapped layout: ``.../scenarioXX_gps.zip/scenarioXX`` where the middle
    # component may be either an extracted folder or a real zip file.
    parent = mapped_path.parent
    if parent.is_file() and parent.suffix.lower() == ".zip":
        return parent
    if parent.name.lower().endswith(".zip"):
        as_file = parent.parent / parent.name
        if as_file.is_file():
            return as_file
        if parent.is_dir():
            return None  # already extracted as a folder
    for folder in (mapped_path.parent, mapped_path.parent.parent, mapped_path):
        if not folder.exists():
            continue
        for z in folder.glob("*_gps.zip"):
            if z.is_file():
                return z
    return None


def ensure_extracted_gps_dir(
    path: str | Path,
    *,
    workspace_root: str | Path | None = None,
) -> Path:
    """Resolve a scenario GPS root, extracting a zip archive once if needed.

    Extracted trees land under ``data/extracted/<scenario>/`` inside the repo.
    """
    import zipfile

    target = Path(path)
    found = _find_gps_root_under(target)
    if found is not None:
        return found
    # Already-extracted folder named like the zip (DeepSense 36/38 layout).
    if target.parent.is_dir() and target.parent.name.lower().endswith(".zip"):
        found = _find_gps_root_under(target.parent)
        if found is not None:
            return found

    zip_path = _locate_gps_zip(target)
    if zip_path is None:
        raise FileNotFoundError(f"GPS root not found and no extractable zip near {target}")

    ws = Path(workspace_root) if workspace_root is not None else _infer_workspace_root(zip_path)
    scenario_key = zip_path.stem.replace("_gps", "")
    out_root = (ws / "data" / "extracted" / scenario_key) if ws is not None else (
        zip_path.parent / "extracted" / scenario_key
    )

    if out_root.exists():
        found = _find_gps_root_under(out_root)
        if found is not None:
            return found

    out_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(out_root)
    (out_root / ".extracted_from").write_text(str(zip_path.resolve()), encoding="utf-8")

    found = _find_gps_root_under(out_root)
    if found is not None:
        return found
    named = out_root / target.name
    found = _find_gps_root_under(named) if named.exists() else None
    if found is not None:
        return found
    raise FileNotFoundError(f"Extracted {zip_path} to {out_root} but unit1/gps1 was not found")


def build_default_scenario_map(root: str | Path) -> dict[str, Path]:
    """Return the known raw DeepSense GPS scenario paths under the workspace."""
    base = Path(root)
    return {
        "scenario36": base / "scenario 36" / "part 1" / "scenario36_gps.zip" / "scenario36",
        "scenario37": base / "scenario 37" / "scenario37_gps.zip" / "scenario37",
        "scenario38": base / "scenario 38" / "scenario38_gps.zip" / "scenario38",
        "scenario39": base / "scenario 39" / "scenario39_gps.zip" / "scenario39",
    }
