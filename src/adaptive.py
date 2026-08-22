"""Adaptive MMSE-ridge selection from an estimated Delay-Doppler spread.

Two selectors are available:

* :func:`ridge_from_doppler_spread` -- the original closed-form degree-2
  polynomial in Doppler spread only.  Report Fig. 6 shows this
  under-performs a fixed ridge at every tested speed (over-regularizes),
  so it is kept as the default / ablation baseline.

* :class:`LearnedRidgeSelector` -- a scikit-learn regressor (gradient-
  boosted trees by default) trained on three features (Doppler spread,
  SNR, relative velocity) rather than Doppler spread alone, fit directly
  against the BER-minimizing ridge found by :func:`calibrate_ridge_mapping`.
  Persisted under ``models/`` so a paper run does not need to recalibrate
  from scratch.  Falls back to the polynomial if sklearn is missing or
  the model has not been trained.
"""

from __future__ import annotations

import pickle
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

from src.config import SimConfig
from src.otfs_modem import ComplexArray

# poly(fd_rms_hz) = c2 * fd^2 + c1 * fd + c0
# Seeded so ridge ≈ 0.03 at 500 Hz, 0.05 at 1 kHz, 0.10 at 2.2 kHz, 0.18 at 2.8 kHz.
RIDGE_POLY_COEFFS: tuple[float, float, float] = (
    2.142857142857e-8,
    8.214285714286e-6,
    0.02275,
)
RIDGE_MIN: float = 0.01
RIDGE_MAX: float = 0.50


def estimate_doppler_spread(h_est: ComplexArray, config: SimConfig) -> float:
    """RMS Doppler spread (Hz) of a sparse DD channel estimate.

    Second moment of |h_est|^2 along the Doppler axis, using wrapped
    (signed) Doppler bin indices.
    """
    power = np.abs(h_est) ** 2
    p_k = np.sum(power, axis=0)
    total = float(np.sum(p_k))
    if total <= 1e-30:
        return 0.0
    p_k = p_k / total
    n = config.N
    k = np.arange(n, dtype=np.float64)
    k_signed = np.where(k >= n / 2.0, k - n, k)
    doppler_hz = k_signed * config.doppler_resolution_hz
    mean = float(np.sum(p_k * doppler_hz))
    rms = float(np.sqrt(max(np.sum(p_k * (doppler_hz - mean) ** 2), 0.0)))
    return rms


def ridge_from_doppler_spread(
    doppler_spread_hz: float,
    coeffs: tuple[float, float, float] = RIDGE_POLY_COEFFS,
) -> float:
    """Predict a Wiener ridge from RMS Doppler spread (Hz)."""
    fd = float(doppler_spread_hz)
    c2, c1, c0 = coeffs
    ridge = c2 * fd * fd + c1 * fd + c0
    return float(np.clip(ridge, RIDGE_MIN, RIDGE_MAX))


@dataclass
class CalibrationData:
    """Grid-search output: one row per (velocity, SNR) cell."""

    fd_rms_hz: np.ndarray
    snr_db: np.ndarray
    velocity_kmh: np.ndarray
    best_ridge: np.ndarray

    @property
    def features(self) -> np.ndarray:
        """Design matrix ``[fd_rms_hz, snr_db, velocity_kmh]``, shape (n, 3)."""
        return np.column_stack([self.fd_rms_hz, self.snr_db, self.velocity_kmh])


def calibrate_ridge_mapping(
    config: SimConfig,
    *,
    ridges: tuple[float, ...] = (0.01, 0.05, 0.10, 0.20, 0.50),
    velocities_kmh: tuple[float, ...] = (30.0, 60.0, 90.0, 120.0, 150.0),
    snr_db_values: tuple[float, ...] = (5.0, 10.0, 15.0, 20.0, 25.0, 30.0),
    n_trials: int = 8,
    verbose: bool = True,
) -> CalibrationData:
    """Grid-search the BER-minimizing ridge over (velocity x SNR).

    Unlike the original single-SNR, single-feature sweep, this varies both
    velocity and SNR so :class:`LearnedRidgeSelector` can learn the joint
    dependence the closed-form polynomial could not represent.  Offline
    helper -- not run by ``main.py``.
    """
    from src.channel import HighMobilityChannel
    from src.otfs_modem import OTFSDemodulator, OTFSModulator
    from src.simulation import run_single_trial

    rows: list[tuple[float, float, float, float]] = []  # (fd_rms, snr, v, best_ridge)
    for vel in velocities_kmh:
        for snr_db in snr_db_values:
            best_ber = 1.0
            best_r = ridges[0]
            best_fd = 0.0
            for ridge in ridges:
                cfg = replace(
                    config,
                    target_velocity_kmh=float(vel),
                    mmse_ridge=float(ridge),
                    adaptive_ridge=False,
                    n_monte_carlo=n_trials,
                )
                mod = OTFSModulator(cfg)
                dem = OTFSDemodulator(cfg)
                ch = HighMobilityChannel(cfg)
                rng = np.random.default_rng(cfg.rng_seed)
                bit_errors = 0
                n_bits = 0
                fd_acc = 0.0
                for _ in range(n_trials):
                    rec, _tx, _y = run_single_trial(
                        mod, dem, ch, snr_db, rng, config=cfg
                    )
                    bit_errors += rec.n_bit_errors
                    n_bits += rec.n_bits
                    fd_acc += rec.doppler_spread_hz
                ber = bit_errors / max(n_bits, 1)
                fd_mean = fd_acc / max(n_trials, 1)
                if verbose:
                    print(
                        f"  v={vel:5.0f} km/h  SNR={snr_db:5.1f} dB  ridge={ridge:.2f}  "
                        f"BER={ber:.4e}  fd_rms={fd_mean:.1f} Hz"
                    )
                if ber < best_ber:
                    best_ber = ber
                    best_r = ridge
                    best_fd = fd_mean
            rows.append((best_fd, float(snr_db), float(vel), best_r))
            if verbose:
                print(
                    f"  -> v={vel:.0f} km/h SNR={snr_db:.1f} dB  best ridge={best_r:.2f} "
                    f"at fd_rms={best_fd:.1f} Hz\n"
                )

    fd = np.array([r[0] for r in rows], dtype=np.float64)
    snr = np.array([r[1] for r in rows], dtype=np.float64)
    vel_arr = np.array([r[2] for r in rows], dtype=np.float64)
    ridge_star = np.array([r[3] for r in rows], dtype=np.float64)
    return CalibrationData(
        fd_rms_hz=fd, snr_db=snr, velocity_kmh=vel_arr, best_ridge=ridge_star
    )


class LearnedRidgeSelector:
    """Learned (fd_rms, SNR, velocity) -> optimal MMSE ridge regressor.

    Default model is a small gradient-boosted-tree regressor.  Falls back
    to :func:`ridge_from_doppler_spread` if scikit-learn is unavailable or
    the model has not been fit/loaded.
    """

    def __init__(self) -> None:
        self._model = None
        self._fitted = False

    def fit(self, data: CalibrationData) -> "LearnedRidgeSelector":
        try:
            from sklearn.ensemble import GradientBoostingRegressor
        except ImportError as exc:  # pragma: no cover - environment dependent
            raise RuntimeError(
                "scikit-learn is required to fit LearnedRidgeSelector; "
                "install it or continue using ridge_from_doppler_spread()."
            ) from exc
        model = GradientBoostingRegressor(
            n_estimators=150,
            max_depth=3,
            learning_rate=0.08,
            subsample=0.9,
            random_state=2026,
        )
        model.fit(data.features, np.clip(data.best_ridge, RIDGE_MIN, RIDGE_MAX))
        self._model = model
        self._fitted = True
        return self

    def predict(self, fd_rms_hz: float, snr_db: float, velocity_kmh: float) -> float:
        """Predict a ridge; falls back to the polynomial if unfit."""
        if not self._fitted or self._model is None:
            return ridge_from_doppler_spread(fd_rms_hz)
        x = np.array([[fd_rms_hz, snr_db, velocity_kmh]], dtype=np.float64)
        ridge = float(self._model.predict(x)[0])
        return float(np.clip(ridge, RIDGE_MIN, RIDGE_MAX))

    def save(self, path: str | Path) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("wb") as f:
            pickle.dump({"model": self._model, "fitted": self._fitted}, f)

    @classmethod
    def load(cls, path: str | Path) -> "LearnedRidgeSelector":
        selector = cls()
        path = Path(path)
        if not path.exists():
            return selector  # unfitted -> predict() falls back to the polynomial
        with path.open("rb") as f:
            state = pickle.load(f)
        selector._model = state.get("model")
        selector._fitted = bool(state.get("fitted", False))
        return selector


_REPO_ROOT = Path(__file__).resolve().parent.parent
_DEFAULT_MODEL_PATH = _REPO_ROOT / "models" / "adaptive_ridge_gbr.pkl"
_default_selector: LearnedRidgeSelector | None = None


def ridge_from_features(
    fd_rms_hz: float,
    snr_db: float,
    velocity_kmh: float,
    *,
    model_path: str | Path = _DEFAULT_MODEL_PATH,
) -> float:
    """Predict a ridge from (Doppler spread, SNR, velocity).

    Loads :class:`LearnedRidgeSelector` from ``model_path`` on first use.
    Falls back to :func:`ridge_from_doppler_spread` if no trained model
    file exists yet -- run ``python -m scripts.train_adaptive_ridge`` once
    to enable it.
    """
    global _default_selector
    if _default_selector is None:
        _default_selector = LearnedRidgeSelector.load(model_path)
    return _default_selector.predict(fd_rms_hz, snr_db, velocity_kmh)
