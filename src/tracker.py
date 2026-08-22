"""Constant-velocity Kalman tracker for OTFS radar measurements.

State is ``[range, velocity]``.  Both quantities are observed each frame
(the OTFS estimator already returns range and radial velocity), so the
update is a two-measurement fusion.  Process noise is a discrete white-
acceleration model with σ_a ≈ 2.5 m/s² (plausible V2V longitudinal
accel).  Measurement noise is taken from Phase-1 MAE at the operating SNR
        (IQR-like; RMSE outliers no longer inflate $R$).
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


class ConstantVelocityKalmanFilter:
    """2-state Kalman filter with state ``[range_m, velocity_mps]``."""

    def __init__(
        self,
        meas_std_range_m: float,
        meas_std_vel_mps: float,
        sigma_accel_mps2: float = 2.5,
        init_range_m: float | None = None,
        init_vel_mps: float | None = None,
    ) -> None:
        self.sigma_accel = float(sigma_accel_mps2)
        r_var = max(float(meas_std_range_m) ** 2, 1e-6)
        v_var = max(float(meas_std_vel_mps) ** 2, 1e-6)
        self.R = np.diag([r_var, v_var]).astype(np.float64)
        self.H = np.eye(2, dtype=np.float64)
        self.x = np.zeros(2, dtype=np.float64)
        if init_range_m is not None:
            self.x[0] = float(init_range_m)
        if init_vel_mps is not None:
            self.x[1] = float(init_vel_mps)
        # Large initial covariance so the first update locks to the measurement.
        self.P = np.diag([r_var * 25.0, v_var * 25.0]).astype(np.float64)
        self.initialized = init_range_m is not None

    def _process_noise(self, dt: float) -> NDArray[np.float64]:
        dt = max(float(dt), 1e-6)
        q = self.sigma_accel ** 2
        dt2 = dt * dt
        dt3 = dt2 * dt
        dt4 = dt2 * dt2
        return q * np.array(
            [[dt4 / 4.0, dt3 / 2.0], [dt3 / 2.0, dt2]],
            dtype=np.float64,
        )

    def predict(self, dt: float) -> None:
        dt = max(float(dt), 1e-6)
        f = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        self.x = f @ self.x
        self.P = f @ self.P @ f.T + self._process_noise(dt)

    def update(self, range_m: float, velocity_mps: float) -> NDArray[np.float64]:
        z = np.array([float(range_m), float(velocity_mps)], dtype=np.float64)
        if not self.initialized:
            self.x = z.copy()
            self.initialized = True
            return self.x.copy()
        s = self.H @ self.P @ self.H.T + self.R
        k = self.P @ self.H.T @ np.linalg.inv(s)
        innovation = z - self.H @ self.x
        self.x = self.x + k @ innovation
        i_kh = np.eye(2) - k @ self.H
        self.P = i_kh @ self.P @ i_kh.T + k @ self.R @ k.T
        return self.x.copy()

    def filter_sequence(
        self,
        ranges_m: NDArray[np.float64],
        velocities_mps: NDArray[np.float64],
        dt_s: NDArray[np.float64],
    ) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Causal predict/update over a measurement sequence.

        ``dt_s[0]`` is ignored (no predict before the first update);
        ``dt_s[i]`` is the interval from frame i-1 to i.
        """
        n = int(ranges_m.size)
        tracked_r = np.zeros(n, dtype=np.float64)
        tracked_v = np.zeros(n, dtype=np.float64)
        for i in range(n):
            if i > 0:
                self.predict(float(dt_s[i]))
            state = self.update(float(ranges_m[i]), float(velocities_mps[i]))
            tracked_r[i] = state[0]
            tracked_v[i] = state[1]
        return tracked_r, tracked_v
