"""Fit and persist the learned adaptive-ridge model (src.adaptive.LearnedRidgeSelector).

Run once (or whenever the PHY numerology changes) before setting
``SimConfig(adaptive_ridge_mode="learned")`` in main.py:

    python -m scripts.train_adaptive_ridge

Produces ``models/adaptive_ridge_gbr.pkl``, loaded automatically by
``src.adaptive.ridge_from_features``.
"""

from __future__ import annotations

from pathlib import Path

from src.adaptive import LearnedRidgeSelector, calibrate_ridge_mapping
from src.config import SimConfig

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "adaptive_ridge_gbr.pkl"


def main() -> None:
    config = SimConfig(n_monte_carlo=1)
    print("Running (velocity x SNR) grid search for adaptive-ridge calibration...")
    data = calibrate_ridge_mapping(
        config,
        ridges=(0.01, 0.05, 0.10, 0.20, 0.35, 0.50),
        velocities_kmh=(30.0, 60.0, 90.0, 120.0, 150.0),
        snr_db_values=(5.0, 10.0, 15.0, 20.0, 25.0, 30.0),
        n_trials=12,
        verbose=True,
    )
    print(f"\nCollected {len(data.best_ridge)} calibration rows. Fitting GradientBoostingRegressor...")
    selector = LearnedRidgeSelector().fit(data)
    selector.save(MODEL_PATH)
    print(f"Saved learned ridge model to {MODEL_PATH}")

    print("\nSanity check against a few held-out (fd_rms, SNR, v) points:")
    for fd, snr, v in [(500.0, 20.0, 60.0), (2200.0, 20.0, 120.0), (1000.0, 10.0, 90.0)]:
        print(f"  fd={fd:6.0f} Hz  SNR={snr:5.1f} dB  v={v:5.0f} km/h  ->  ridge={selector.predict(fd, snr, v):.4f}")


if __name__ == "__main__":
    main()
