"""Plot |dθ/dt| histograms for DeepSense scenarios 36-39.

    python -m scripts.plot_azimuth_rates
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.predictive_simulation import load_or_build_trajectory
from src.synthetic_trajectory import azimuth_rate_series

FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    frames = {}
    for name, label in (
        ("scenario36", "S36 highway"),
        ("scenario37", "S37 highway"),
        ("scenario38", "S38 urban"),
        ("scenario39", "S39 urban"),
    ):
        try:
            frames[label] = load_or_build_trajectory(ROOT, name)
        except Exception as exc:
            print(f"skip {name}: {exc}")

    if not frames:
        raise SystemExit("No trajectories available.")

    fig, axes = plt.subplots(1, len(frames), figsize=(3.2 * len(frames), 3.4), sharey=True)
    if len(frames) == 1:
        axes = [axes]
    for ax, (name, frame) in zip(axes, frames.items()):
        rate = azimuth_rate_series(frame) * 180.0 / np.pi
        ax.hist(rate, bins=40, color="#1f4e79", alpha=0.85)
        ax.set_title(name)
        ax.set_xlabel("|dθ/dt| (deg/s)")
        med = float(np.median(rate))
        p90 = float(np.quantile(rate, 0.9))
        ax.axvline(med, color="#9b2d30", linestyle="--", label=f"med={med:.2f}")
        ax.axvline(p90, color="#e9c46a", linestyle=":", label=f"p90={p90:.2f}")
        ax.legend(fontsize=7)
        print(f"{name}: median={med:.3f} deg/s, p90={p90:.3f}, n={rate.size}")
    axes[0].set_ylabel("Count")
    fig.suptitle("Azimuth rate by DeepSense scenario", y=1.02)
    fig.tight_layout()
    stem = "fig21_azimuth_rate_by_scenario"
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    print(f"wrote {stem}")


if __name__ == "__main__":
    main()
