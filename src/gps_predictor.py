"""GPS-aided forward Doppler prediction and waveform pre-compensation."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.config import SPEED_OF_LIGHT

RealArray = NDArray[np.float64]
ComplexArray = NDArray[np.complex128]


@dataclass(frozen=True)
class PredictionResult:
    """One-step-ahead kinematic and Doppler prediction."""

    predicted_range_m: float
    predicted_velocity_mps: float
    predicted_comm_doppler_hz: float
    predicted_radar_doppler_hz: float
    horizon_s: float
    predicted_azimuth_rad: float = 0.0
    predicted_azimuth_std_rad: float = float("nan")
    predicted_range_std_m: float = float("nan")


def wrap_angle_rad(angle_rad: float) -> float:
    """Wrap an angle to (-pi, pi]."""
    return float(np.arctan2(np.sin(float(angle_rad)), np.cos(float(angle_rad))))


def prediction_from_state(
    carrier_hz: float,
    range_m: float,
    velocity_mps: float,
    horizon_s: float,
    azimuth_rad: float = 0.0,
    *,
    azimuth_std_rad: float = float("nan"),
    range_std_m: float = float("nan"),
) -> PredictionResult:
    """Pack a kinematic triple into the shared forecast dataclass."""
    v_hat = float(velocity_mps)
    comm = float(carrier_hz) * v_hat / SPEED_OF_LIGHT
    return PredictionResult(
        predicted_range_m=float(range_m),
        predicted_velocity_mps=v_hat,
        predicted_comm_doppler_hz=comm,
        predicted_radar_doppler_hz=2.0 * comm,
        horizon_s=float(horizon_s),
        predicted_azimuth_rad=wrap_angle_rad(azimuth_rad),
        predicted_azimuth_std_rad=float(azimuth_std_rad),
        predicted_range_std_m=float(range_std_m),
    )


class GPSVelocityPredictor:
    """Constant-velocity Kalman predictor specialized for relative range history."""

    def __init__(
        self,
        carrier_hz: float,
        process_accel_std_mps2: float = 2.5,
        meas_std_range_m: float = 1.5,
        meas_std_vel_mps: float = 1.5,
        history_len: int = 32,
    ) -> None:
        self.carrier_hz = float(carrier_hz)
        self.sigma_accel = float(process_accel_std_mps2)
        self.R = np.diag(
            [
                max(float(meas_std_range_m) ** 2, 1e-6),
                max(float(meas_std_vel_mps) ** 2, 1e-6),
            ]
        ).astype(np.float64)
        self.H = np.eye(2, dtype=np.float64)
        self.x = np.zeros(2, dtype=np.float64)
        self.P = np.diag([100.0, 100.0]).astype(np.float64)
        self.initialized = False
        self.last_azimuth_rad: float = 0.0
        self.history: deque[tuple[float, float, float]] = deque(maxlen=max(int(history_len), 2))

    def _process_noise(self, dt_s: float) -> RealArray:
        dt = max(float(dt_s), 1e-6)
        q = self.sigma_accel ** 2
        dt2 = dt * dt
        dt3 = dt2 * dt
        dt4 = dt2 * dt2
        return q * np.array(
            [[dt4 / 4.0, dt3 / 2.0], [dt3 / 2.0, dt2]],
            dtype=np.float64,
        )

    def predict_state(self, dt_s: float) -> tuple[RealArray, RealArray]:
        """Return the predicted state/covariance without mutating the filter."""
        dt = max(float(dt_s), 1e-6)
        f = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        x_pred = f @ self.x
        p_pred = f @ self.P @ f.T + self._process_noise(dt)
        return x_pred, p_pred

    def predict(self, dt_s: float) -> None:
        """Advance the internal state by ``dt_s`` seconds."""
        self.x, self.P = self.predict_state(dt_s)

    def update(self, range_m: float, velocity_mps: float) -> None:
        """Measurement update with observed relative range and radial velocity."""
        z = np.array([float(range_m), float(velocity_mps)], dtype=np.float64)
        if not self.initialized:
            self.x = z.copy()
            self.P = np.diag([self.R[0, 0] * 25.0, self.R[1, 1] * 25.0]).astype(np.float64)
            self.initialized = True
            return
        s = self.H @ self.P @ self.H.T + self.R
        k = self.P @ self.H.T @ np.linalg.inv(s)
        innovation = z - self.H @ self.x
        self.x = self.x + k @ innovation
        i_kh = np.eye(2, dtype=np.float64) - k @ self.H
        self.P = i_kh @ self.P @ i_kh.T + k @ self.R @ k.T

    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        """Consume a measurement sequence one frame at a time."""
        ts = float(timestamp_s)
        if self.history:
            dt = ts - self.history[-1][0]
            if dt > 0.0:
                self.predict(dt)
        self.update(range_m, velocity_mps)
        if azimuth_rad is not None:
            self.last_azimuth_rad = wrap_angle_rad(azimuth_rad)
        self.history.append((ts, float(range_m), float(velocity_mps)))

    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        """Forecast relative state and comm/radar Doppler over ``horizon_s``.

        Azimuth is a lag-1 copy (this filter is 2-state range/velocity only).
        """
        x_pred, _p_pred = self.predict_state(float(horizon_s))
        return prediction_from_state(
            self.carrier_hz,
            float(x_pred[0]),
            float(x_pred[1]),
            float(horizon_s),
            self.last_azimuth_rad,
        )


def phase_ramp(
    n_samples: int,
    sample_rate_hz: float,
    doppler_hz: float,
    *,
    sign: float = -1.0,
) -> ComplexArray:
    """Return a complex exponential used for Doppler pre/post compensation."""
    t = np.arange(int(n_samples), dtype=np.float64) / float(sample_rate_hz)
    ramp = np.exp(1j * sign * 2.0 * np.pi * float(doppler_hz) * t)
    return np.asarray(ramp, dtype=np.complex128)


def apply_doppler_precompensation(
    signal: ComplexArray,
    sample_rate_hz: float,
    predicted_doppler_hz: float,
) -> ComplexArray:
    """Pre-rotate a time-domain waveform to cancel the predicted Doppler."""
    ramp = phase_ramp(signal.size, sample_rate_hz, predicted_doppler_hz, sign=-1.0)
    return np.asarray(signal, dtype=np.complex128) * ramp


class LinearExtrapolationPredictor:
    """Constant-turn-rate / constant-acceleration linear baseline.

    Azimuth uses a wrap-aware finite-difference rate over the last ``rate_window``
    samples; range/velocity use the matching acceleration estimate.
    """

    def __init__(
        self,
        carrier_hz: float,
        *,
        rate_window: int = 5,
        history_len: int = 32,
    ) -> None:
        self.carrier_hz = float(carrier_hz)
        self.rate_window = max(int(rate_window), 2)
        self.history: deque[tuple[float, float, float, float]] = deque(
            maxlen=max(int(history_len), self.rate_window)
        )

    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        azimuth_rad: float | None = None,
    ) -> None:
        az = wrap_angle_rad(0.0 if azimuth_rad is None else float(azimuth_rad))
        self.history.append((float(timestamp_s), float(range_m), float(velocity_mps), az))

    def _rates(self) -> tuple[float, float, float, float, float]:
        """Return (r, v, az, omega_rad_s, accel_mps2) from the recent window."""
        if not self.history:
            return 0.0, 0.0, 0.0, 0.0, 0.0
        rows = list(self.history)[-self.rate_window :]
        t = np.asarray([p[0] for p in rows], dtype=np.float64)
        r = np.asarray([p[1] for p in rows], dtype=np.float64)
        v = np.asarray([p[2] for p in rows], dtype=np.float64)
        az = np.asarray([p[3] for p in rows], dtype=np.float64)
        r_last, v_last, az_last = float(r[-1]), float(v[-1]), float(az[-1])
        if len(rows) < 2:
            return r_last, v_last, az_last, 0.0, 0.0
        dt = np.diff(t)
        dt = np.maximum(dt, 1e-6)
        daz = np.arctan2(np.sin(np.diff(az)), np.cos(np.diff(az)))
        omega = float(np.mean(daz / dt))
        accel = float(np.mean(np.diff(v) / dt))
        return r_last, v_last, az_last, omega, accel

    def predict_horizon(self, horizon_s: float) -> PredictionResult:
        h = float(horizon_s)
        r, v, az, omega, accel = self._rates()
        r_hat = r + v * h + 0.5 * accel * h * h
        v_hat = v + accel * h
        az_hat = wrap_angle_rad(az + omega * h)
        return prediction_from_state(self.carrier_hz, r_hat, v_hat, h, az_hat)
