"""Dump causal GPS windows for Scenarios 36-39.

    python -m scripts.build_gps_windows
"""

from __future__ import annotations

from pathlib import Path

from src.config import SimConfig
from src.data_generator import (
    assert_causal_windows,
    save_windows_npz,
    windows_from_trajectory,
)
from src.predictive_simulation import load_or_build_trajectory

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "ml"

SCENARIOS = (
    ("scenario36", "s36"),
    ("scenario37", "s37"),
    ("scenario38", "s38"),
    ("scenario39", "s39"),
)


def build_scenario(name: str, short: str, window: int, gps_rate_hz: float) -> Path | None:
    try:
        frame = load_or_build_trajectory(ROOT, name)
    except FileNotFoundError as exc:
        print(f"Skipping {name}: {exc}")
        return None
    x, y, idx, horizons = windows_from_trajectory(
        frame, window=window, gps_rate_hz=gps_rate_hz
    )
    assert_causal_windows(x, idx, window)
    path = save_windows_npz(
        OUT_DIR / f"{short}_train.npz",
        x,
        y,
        idx,
        horizons_s=horizons,
        scenario_name=name,
        window=window,
    )
    print(f"{name}: {x.shape[0]} windows -> {path}")
    return path


def main() -> None:
    cfg = SimConfig()
    window = cfg.history_window_samples
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    built = [
        build_scenario(name, short, window, cfg.gps_update_rate_hz)
        for name, short in SCENARIOS
    ]
    if all(p is None for p in built):
        raise SystemExit("No GPS trajectories found. Place DeepSense logs under the repo root.")


if __name__ == "__main__":
    main()
