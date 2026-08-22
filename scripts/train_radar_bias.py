"""Fit reactive and split-precomp radar bias calibrators; plot vs CRLB.

    python -m scripts.train_radar_bias

Writes ``models/radar_bias_ridge.pkl`` and ``models/radar_bias_split.pkl``
plus ``fig25_bias_calibration``.  Does **not** enable the pickle in default
Phase 1 (headline tables stay uncorrected).
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.bias_calibration import RadarBiasCalibrator, collect_calibration_data
from src.config import SimConfig
from src.simulation import run_monte_carlo

FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
MODEL_REACTIVE = ROOT / "models" / "radar_bias_ridge.pkl"
MODEL_SPLIT = ROOT / "models" / "radar_bias_split.pkl"


def main() -> None:
    config = SimConfig(n_monte_carlo=1, radar_bias_model_path=None)
    snrs = (10.0, 15.0, 20.0, 25.0, 30.0)
    n_per = 40

    print("Collecting reactive calibration trials...")
    data_r = collect_calibration_data(
        config, snr_db_values=snrs, n_trials_per_point=n_per, trial_mode="reactive"
    )
    cal_r = RadarBiasCalibrator().fit(data_r)
    cal_r.save(MODEL_REACTIVE)
    print(f"Saved {MODEL_REACTIVE}")

    print("Collecting split-precomp calibration trials...")
    data_s = collect_calibration_data(
        config, snr_db_values=snrs, n_trials_per_point=n_per, trial_mode="split"
    )
    cal_s = RadarBiasCalibrator().fit(data_s)
    cal_s.save(MODEL_SPLIT)
    print(f"Saved {MODEL_SPLIT}")

    # Companion Monte Carlo: uncorrected vs reactive-corrected (not headline Phase 1).
    print("Monte Carlo: uncorrected vs bias-corrected (companion)...")
    cfg_base = SimConfig(
        use_iterative_equalizer=True,
        adaptive_ridge=False,
        radar_bias_model_path=None,
        n_monte_carlo=int(__import__("os").environ.get("OTFS_MC_TRIALS", "80")),
    )
    res_raw = run_monte_carlo(cfg_base, verbose=True, collect_snapshot=False)
    res_corr = run_monte_carlo(
        replace(cfg_base, radar_bias_model_path=str(MODEL_REACTIVE)),
        verbose=True,
        collect_snapshot=False,
    )

    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    ax.semilogy(res_raw.snr_db, np.maximum(res_raw.range_rmse_m, 1e-3), "o-", color="#9b2d30", label="Uncorrected")
    ax.semilogy(
        res_corr.snr_db,
        np.maximum(res_corr.range_rmse_m, 1e-3),
        "s--",
        color="#1f4e79",
        label="Bias-corrected",
    )
    crlb = res_raw.extra.get("crlb_range_m")
    if crlb is not None and len(crlb):
        ax.semilogy(res_raw.snr_db, np.maximum(crlb, 1e-4), ":", color="#2a9d8f", label="CRLB (range)")
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("Range RMSE (m)")
    ax.set_title("Radar bias calibrator (companion, not Phase-1 headline)")
    ax.legend()
    fig.tight_layout()
    stem = "fig25_bias_calibration"
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {stem}")

    r_bias, v_bias = cal_r.predict_bias(0.25, 0.25, 20.0)
    print(f"Reactive example correction @20 dB: {r_bias:+.3f} m, {v_bias:+.3f} m/s")


if __name__ == "__main__":
    main()
