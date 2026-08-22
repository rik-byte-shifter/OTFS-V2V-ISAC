"""Learned correction for the radar estimator's systematic (quarter-bin) bias.

The technical report's Table 4 shows RMSE sitting ~9-9.5x the CRLB at high
SNR while IQR stays tight (0.27 m at 30 dB) -- i.e. the gap to the CRLB is
dominated by a *systematic* bias, not thermal scatter.  The parabolic/
quadratic sub-bin interpolators in ``src/isac_estimator.py`` are the likely
source.  This module learns the correction from Monte Carlo trials where
ground truth is known, using ridge regression on fractional bin position
and SNR -- quantities the receiver already has at inference time.

Usage
-----
1. Generate a calibration set with :func:`collect_calibration_data`.
2. Fit with :class:`RadarBiasCalibrator` and :meth:`save`.
3. Set ``SimConfig.radar_bias_model_path`` (or call :meth:`correct` directly)
   to subtract the learned bias from a fresh :class:`RadarEstimate`.

A model trained on reactive ``run_single_trial`` peaks does not automatically
transfer to split-precomp residuals near DC; retrain for that regime if
needed.
"""

from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from src.config import SimConfig
from src.isac_estimator import RadarEstimate


@dataclass
class BiasCalibrationData:
    """One row per Monte Carlo trial: features + signed estimation error."""

    delay_bins_frac: np.ndarray  # fractional part of the estimated delay bin
    doppler_bins_frac: np.ndarray  # fractional part of the estimated Doppler bin
    snr_db: np.ndarray
    range_error_m: np.ndarray
    velocity_error_mps: np.ndarray

    @property
    def range_features(self) -> np.ndarray:
        return np.column_stack([self.delay_bins_frac, self.snr_db])

    @property
    def velocity_features(self) -> np.ndarray:
        return np.column_stack([self.doppler_bins_frac, self.snr_db])


def collect_calibration_data(
    config: SimConfig,
    *,
    snr_db_values: tuple[float, ...] = (10.0, 15.0, 20.0, 25.0, 30.0),
    n_trials_per_point: int = 60,
    trial_mode: str = "reactive",
) -> BiasCalibrationData:
    """Run Monte Carlo trials with known ground truth and record raw errors.

    ``trial_mode``:
      - ``"reactive"``: :func:`src.simulation.run_single_trial`
      - ``"split"``: predictive trial with split pre-compensation (near-DC residuals)
    """
    from src.channel import HighMobilityChannel
    from src.gps_predictor import prediction_from_state
    from src.otfs_modem import OTFSDemodulator, OTFSModulator
    from src.simulation import run_predictive_trial, run_single_trial

    mod = OTFSModulator(config)
    dem = OTFSDemodulator(config)
    ch = HighMobilityChannel(config)
    rng = np.random.default_rng(config.rng_seed + 777)

    delay_frac: list[float] = []
    doppler_frac: list[float] = []
    snrs: list[float] = []
    range_err: list[float] = []
    vel_err: list[float] = []

    mode = str(trial_mode).lower()
    for snr_db in snr_db_values:
        for _ in range(n_trials_per_point):
            if mode in ("split", "split_precomp", "predictive"):
                # Oracle kinematics for residual-near-DC collection only.
                pred = prediction_from_state(
                    config.carrier_freq_hz,
                    config.target_range_m,
                    config.target_velocity_mps,
                    config.prediction_horizon_s,
                    0.0,
                )
                rec, _tx, _y = run_predictive_trial(
                    mod,
                    dem,
                    ch,
                    snr_db,
                    rng,
                    pred,
                    config=config,
                    precomp_mode="split",
                )
            else:
                rec, _tx, _y = run_single_trial(mod, dem, ch, snr_db, rng, config=config)
            delay_frac.append(float(rec.radar.delay_bins % 1.0))
            doppler_frac.append(float(rec.radar.doppler_bins % 1.0))
            snrs.append(float(rec.radar_snr_db))
            range_err.append(float(rec.range_error_m))
            vel_err.append(float(rec.velocity_error_mps))

    return BiasCalibrationData(
        delay_bins_frac=np.asarray(delay_frac),
        doppler_bins_frac=np.asarray(doppler_frac),
        snr_db=np.asarray(snrs),
        range_error_m=np.asarray(range_err),
        velocity_error_mps=np.asarray(vel_err),
    )


class RadarBiasCalibrator:
    """Learned (range bias, velocity bias) predictor, subtracted at inference.

    Two independent ridge regressions predict the expected signed error given
    the estimator's own reported fractional bin position and SNR.  Subtracting
    the prediction is a calibration step, not a new estimator: it never uses
    ground truth at inference time.
    """

    def __init__(self) -> None:
        self._range_model = None
        self._vel_model = None
        self._fitted = False

    def fit(self, data: BiasCalibrationData) -> "RadarBiasCalibrator":
        from sklearn.linear_model import Ridge

        self._range_model = Ridge(alpha=1.0).fit(data.range_features, data.range_error_m)
        self._vel_model = Ridge(alpha=1.0).fit(data.velocity_features, data.velocity_error_mps)
        self._fitted = True
        return self

    def predict_bias(
        self, delay_bins_frac: float, doppler_bins_frac: float, snr_db: float
    ) -> tuple[float, float]:
        """Return (predicted range bias in m, predicted velocity bias in m/s)."""
        if not self._fitted:
            return 0.0, 0.0
        x_r = np.array([[delay_bins_frac % 1.0, snr_db]], dtype=np.float64)
        x_v = np.array([[doppler_bins_frac % 1.0, snr_db]], dtype=np.float64)
        return (
            float(self._range_model.predict(x_r)[0]),
            float(self._vel_model.predict(x_v)[0]),
        )

    def correct(self, estimate: RadarEstimate, snr_db: float) -> RadarEstimate:
        """Return a bias-corrected copy of a :class:`RadarEstimate`."""
        range_bias, vel_bias = self.predict_bias(
            estimate.delay_bins, estimate.doppler_bins, snr_db
        )
        return RadarEstimate(
            range_m=estimate.range_m - range_bias,
            velocity_mps=estimate.velocity_mps - vel_bias,
            delay_s=estimate.delay_s,
            doppler_hz=estimate.doppler_hz,
            delay_bins=estimate.delay_bins,
            doppler_bins=estimate.doppler_bins,
            peak_magnitude=estimate.peak_magnitude,
        )

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump(
                {"range_model": self._range_model, "vel_model": self._vel_model, "fitted": self._fitted},
                f,
            )

    @classmethod
    def load(cls, path: str | Path) -> "RadarBiasCalibrator":
        calibrator = cls()
        path = Path(path)
        if not path.exists():
            return calibrator
        with path.open("rb") as f:
            state = pickle.load(f)
        calibrator._range_model = state.get("range_model")
        calibrator._vel_model = state.get("vel_model")
        calibrator._fitted = bool(state.get("fitted", False))
        return calibrator
