"""Regime-aware, uncertainty-gated GPS-predictive Doppler compensation.

This module is the "basic ML, no deep learning" novelty layer discussed for
the paper. It replaces the single constant-velocity (CV) Kalman predictor in
``src/gps_predictor.py`` with two additions, both classical estimation /
classical ML:

1. :class:`MobilityRegimeClassifier` -- a Gaussian Mixture Model over short-
   horizon GPS kinematic features (acceleration, jerk, heading-rate) that
   softly classifies the current driving regime (cruise / accelerate-or-
   brake / turning). This directly targets the limitation the technical
   report names for Fig. 15 ("excursions coincide with acceleration changes
   the constant-velocity model cannot see").

2. :class:`IMMVelocityPredictor` -- a two-model Interacting Multiple Model
   filter (constant-velocity + constant-acceleration, both expressed in a
   shared [range, velocity, acceleration] state so their estimates can be
   properly mixed) that forecasts v_rel with an explicit posterior
   uncertainty, instead of the single point estimate the original
   ``GPSVelocityPredictor`` provides.

3. :func:`uncertainty_gated_doppler` -- blends the IMM's predicted Doppler
   with the *reactive* fallback (zero pre-compensation) in proportion to
   the forecast's confidence, so that a low-confidence prediction backs off
   toward the reactive baseline instead of applying a potentially wrong
   full-strength pre-compensation ramp. This gives the system a defensible
   "no worse than baseline in the low-confidence limit" property.

Nothing here requires a neural network; both the GMM and the IMM are
textbook classical estimation / classical ML tools.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.config import SPEED_OF_LIGHT

RealArray = NDArray[np.float64]

REGIME_NAMES: tuple[str, ...] = ("cruise", "accel_or_brake", "turning")


# --------------------------------------------------------------------------
# 1. Mobility-regime classifier (Gaussian Mixture Model)
# --------------------------------------------------------------------------


@dataclass
class RegimeFeatures:
    """Short-horizon kinematic features derived from a GPS history window."""

    acceleration_mps2: float
    jerk_mps3: float
    heading_rate_radps: float


def features_from_history(
    timestamps_s: RealArray,
    velocities_mps: RealArray,
    headings_rad: RealArray | None = None,
) -> RegimeFeatures:
    """Finite-difference (accel, jerk, heading-rate) from a short GPS window.

    Expects >=3 samples (>=4 for a well-conditioned jerk estimate); shorter
    windows fall back to zero for the higher-order terms rather than raising,
    since the classifier only needs a soft regime estimate, not an exact one.
    """
    t = np.asarray(timestamps_s, dtype=np.float64)
    v = np.asarray(velocities_mps, dtype=np.float64)
    if t.size < 2:
        return RegimeFeatures(0.0, 0.0, 0.0)
    dt = np.diff(t)
    dt[dt <= 0.0] = 1e-3
    accel = np.diff(v) / dt
    a_now = float(accel[-1]) if accel.size else 0.0
    jerk_now = 0.0
    if accel.size >= 2:
        dt_a = dt[1:] if dt.size == accel.size else dt[-accel.size + 1 :]
        jerk = np.diff(accel) / dt[-accel.size + 1 :] if accel.size >= 2 else np.array([0.0])
        jerk_now = float(jerk[-1]) if jerk.size else 0.0
    heading_rate = 0.0
    if headings_rad is not None:
        h = np.asarray(headings_rad, dtype=np.float64)
        if h.size >= 2:
            dh = np.diff(np.unwrap(h))
            heading_rate = float(dh[-1] / dt[-1])
    return RegimeFeatures(acceleration_mps2=a_now, jerk_mps3=jerk_now, heading_rate_radps=heading_rate)


class MobilityRegimeClassifier:
    """Soft {cruise, accelerate/brake, turning} classifier via a 3-component GMM.

    Unsupervised: fit once on a pool of (acceleration, jerk, heading-rate)
    triples pooled across the available GPS traces (e.g. both DeepSense
    scenarios), then used online per-frame via :meth:`predict_proba`.
    Components are sorted at fit time so index 0 is always the
    lowest-|acceleration| cluster ("cruise"), making the resulting labels
    stable and interpretable without needing ground-truth regime labels.
    """

    def __init__(self, n_regimes: int = 3, random_state: int = 2026) -> None:
        self.n_regimes = int(n_regimes)
        self.random_state = int(random_state)
        self._gmm = None
        self._order: np.ndarray | None = None  # maps sorted index -> raw component index
        self._mean: RealArray | None = None
        self._std: RealArray | None = None

    def fit(self, features: list[RegimeFeatures]) -> "MobilityRegimeClassifier":
        from sklearn.mixture import GaussianMixture

        x = np.array(
            [[f.acceleration_mps2, f.jerk_mps3, f.heading_rate_radps] for f in features],
            dtype=np.float64,
        )
        self._mean = x.mean(axis=0)
        self._std = x.std(axis=0)
        self._std[self._std < 1e-6] = 1.0
        x_norm = (x - self._mean) / self._std

        gmm = GaussianMixture(
            n_components=self.n_regimes, covariance_type="full", random_state=self.random_state, n_init=4
        )
        gmm.fit(x_norm)
        # Order components by mean |acceleration| (normalized units) ascending,
        # so component 0 is always the calmest ("cruise") regardless of the
        # arbitrary label GaussianMixture assigned during fitting.
        accel_energy = np.abs(gmm.means_[:, 0])
        order = np.argsort(accel_energy)
        self._gmm = gmm
        self._order = order
        return self

    def predict_proba(self, features: RegimeFeatures) -> RealArray:
        """Soft regime membership, ordered [cruise, accel_or_brake, turning].

        Returns a uniform distribution (maximum uncertainty) if unfit, so
        callers never crash on a missing calibration step -- they simply get
        no regime information yet.
        """
        if self._gmm is None or self._order is None or self._mean is None or self._std is None:
            return np.full(self.n_regimes, 1.0 / self.n_regimes, dtype=np.float64)
        x = np.array(
            [[features.acceleration_mps2, features.jerk_mps3, features.heading_rate_radps]],
            dtype=np.float64,
        )
        x_norm = (x - self._mean) / self._std
        proba_raw = self._gmm.predict_proba(x_norm)[0]
        return proba_raw[self._order]

    def predict_regime(self, features: RegimeFeatures) -> str:
        proba = self.predict_proba(features)
        idx = int(np.argmax(proba))
        return REGIME_NAMES[min(idx, len(REGIME_NAMES) - 1)]


# --------------------------------------------------------------------------
# 2. Two-model Interacting Multiple Model (IMM) velocity predictor
# --------------------------------------------------------------------------


def _cv_transition(dt: float) -> RealArray:
    return np.array([[1.0, dt, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 0.0]], dtype=np.float64)


def _ca_transition(dt: float) -> RealArray:
    return np.array(
        [[1.0, dt, 0.5 * dt * dt], [0.0, 1.0, dt], [0.0, 0.0, 1.0]], dtype=np.float64
    )


class IMMVelocityPredictor:
    """Two-model (CV, CA) Interacting Multiple Model filter over [R, v, a].

    Both sub-models share the same 3-D state ``[range, velocity,
    acceleration]`` so mixing between them (the step that distinguishes a
    real IMM from just running two independent filters and picking one) is
    a plain linear combination, no state-space projection needed.

    * Model 0 ("CV"): acceleration held at (noisy) zero -- matches the
      original ``GPSVelocityPredictor``.
    * Model 1 ("CA"): acceleration free-running with its own process noise
      -- tracks braking/accelerating events the CV model cannot see.

    The mode-transition matrix ``Pi`` controls how "sticky" each regime is;
    defaults favor staying in the current mode (0.92 self-transition), which
    is the standard choice absent scenario-specific tuning data.
    """

    def __init__(
        self,
        carrier_hz: float,
        *,
        meas_std_range_m: float = 1.5,
        meas_std_vel_mps: float = 1.5,
        process_accel_std_cv_mps2: float = 0.5,
        process_accel_std_ca_mps2: float = 3.5,
        process_jerk_std_ca_mps3: float = 4.0,
        mode_transition: RealArray | None = None,
    ) -> None:
        self.carrier_hz = float(carrier_hz)
        self.meas_std_range_m = float(meas_std_range_m)
        self.meas_std_vel_mps = float(meas_std_vel_mps)
        self.sigma_a_cv = float(process_accel_std_cv_mps2)
        self.sigma_a_ca = float(process_accel_std_ca_mps2)
        self.sigma_j_ca = float(process_jerk_std_ca_mps3)
        self.Pi = (
            np.array([[0.92, 0.08], [0.08, 0.92]], dtype=np.float64)
            if mode_transition is None
            else np.asarray(mode_transition, dtype=np.float64)
        )

        self.H = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float64)
        self.R = np.diag([meas_std_range_m**2, meas_std_vel_mps**2]).astype(np.float64)

        self.x = [np.zeros(3, dtype=np.float64), np.zeros(3, dtype=np.float64)]
        self.P = [np.diag([100.0, 100.0, 25.0]).astype(np.float64) for _ in range(2)]
        self.mu = np.array([0.5, 0.5], dtype=np.float64)
        self.initialized = False
        self.last_azimuth_rad: float = 0.0

    # -- process noise -----------------------------------------------------
    def _process_noise(self, dt: float, model: int) -> RealArray:
        dt = max(dt, 1e-6)
        if model == 0:  # CV: small acceleration noise only, standard CV Q
            q = self.sigma_a_cv**2
            dt2, dt3, dt4 = dt * dt, dt**3, dt**4
            Q = np.zeros((3, 3), dtype=np.float64)
            Q[:2, :2] = q * np.array([[dt4 / 4.0, dt3 / 2.0], [dt3 / 2.0, dt2]])
            Q[2, 2] = 1e-4  # acceleration state pinned near zero
            return Q
        # CA: jerk-driven process noise on acceleration, standard CA Q
        q = self.sigma_j_ca**2
        dt2, dt3, dt4, dt5 = dt * dt, dt**3, dt**4, dt**5
        return q * np.array(
            [
                [dt5 / 20.0, dt4 / 8.0, dt3 / 6.0],
                [dt4 / 8.0, dt3 / 3.0, dt2 / 2.0],
                [dt3 / 6.0, dt2 / 2.0, dt],
            ],
            dtype=np.float64,
        )

    def _transition(self, dt: float, model: int) -> RealArray:
        return _cv_transition(dt) if model == 0 else _ca_transition(dt)

    def _kf_predict(self, x: RealArray, P: RealArray, dt: float, model: int) -> tuple[RealArray, RealArray]:
        F = self._transition(dt, model)
        Q = self._process_noise(dt, model)
        return F @ x, F @ P @ F.T + Q

    def _kf_update(
        self, x_pred: RealArray, P_pred: RealArray, z: RealArray
    ) -> tuple[RealArray, RealArray, float]:
        y = z - self.H @ x_pred
        S = self.H @ P_pred @ self.H.T + self.R
        K = P_pred @ self.H.T @ np.linalg.inv(S)
        x_upd = x_pred + K @ y
        I = np.eye(3, dtype=np.float64)
        P_upd = (I - K @ self.H) @ P_pred @ (I - K @ self.H).T + K @ self.R @ K.T
        # Gaussian innovation likelihood, for the IMM mode-probability update.
        sign, logdet = np.linalg.slogdet(2.0 * np.pi * S)
        likelihood = float(np.exp(-0.5 * (y @ np.linalg.inv(S) @ y + logdet))) if sign > 0 else 1e-300
        return x_upd, P_upd, max(likelihood, 1e-300)

    def ingest(
        self,
        timestamp_s: float,
        range_m: float,
        velocity_mps: float,
        dt_hint: float | None = None,
        azimuth_rad: float | None = None,
    ) -> None:
        """Standard IMM cycle: mix -> predict+update each model -> reweight."""
        if azimuth_rad is not None:
            from src.gps_predictor import wrap_angle_rad

            self.last_azimuth_rad = wrap_angle_rad(azimuth_rad)
        z = np.array([float(range_m), float(velocity_mps)], dtype=np.float64)
        if not self.initialized:
            self.x = [z[0], z[1], 0.0], [z[0], z[1], 0.0]
            self.x = [np.array(s, dtype=np.float64) for s in self.x]
            self.P = [
                np.diag([self.meas_std_range_m**2 * 25.0, self.meas_std_vel_mps**2 * 25.0, 25.0]).astype(np.float64)
                for _ in range(2)
            ]
            self.mu = np.array([0.5, 0.5], dtype=np.float64)
            self._last_t = float(timestamp_s)
            self.initialized = True
            return

        dt = float(dt_hint) if dt_hint is not None else float(timestamp_s) - self._last_t
        dt = max(dt, 1e-6)
        self._last_t = float(timestamp_s)

        # --- Mixing (the step a "poor man's IMM" skips) -------------------
        c_bar = self.Pi.T @ self.mu  # normalizing constants per model j
        c_bar = np.clip(c_bar, 1e-300, None)
        mix_weights = (self.Pi * self.mu[:, None]) / c_bar[None, :]  # mix_weights[i, j] = P(model i | model j)

        x_mixed = [np.zeros(3, dtype=np.float64) for _ in range(2)]
        for j in range(2):
            for i in range(2):
                x_mixed[j] += mix_weights[i, j] * self.x[i]
        P_mixed = [np.zeros((3, 3), dtype=np.float64) for _ in range(2)]
        for j in range(2):
            for i in range(2):
                diff = self.x[i] - x_mixed[j]
                P_mixed[j] += mix_weights[i, j] * (self.P[i] + np.outer(diff, diff))

        # --- Mode-matched predict + update ---------------------------------
        x_upd, P_upd, likelihoods = [], [], np.zeros(2, dtype=np.float64)
        for j in range(2):
            x_pred, P_pred = self._kf_predict(x_mixed[j], P_mixed[j], dt, j)
            x_j, P_j, lik = self._kf_update(x_pred, P_pred, z)
            x_upd.append(x_j)
            P_upd.append(P_j)
            likelihoods[j] = lik

        # --- Mode probability update ---------------------------------------
        mu_unnorm = c_bar * likelihoods
        total = float(np.sum(mu_unnorm))
        self.mu = mu_unnorm / total if total > 1e-300 else np.array([0.5, 0.5])
        self.x = x_upd
        self.P = P_upd

    def combined_state(self) -> tuple[RealArray, RealArray]:
        """Probability-weighted combined [R, v, a] estimate and covariance."""
        if not self.initialized:
            return np.zeros(3), np.diag([1e6, 1e6, 1e6])
        x_comb = self.mu[0] * self.x[0] + self.mu[1] * self.x[1]
        P_comb = np.zeros((3, 3), dtype=np.float64)
        for j in range(2):
            diff = self.x[j] - x_comb
            P_comb += self.mu[j] * (self.P[j] + np.outer(diff, diff))
        return x_comb, P_comb

    def predict_horizon(self, horizon_s: float) -> "IMMPredictionResult":
        """Forecast the combined state forward by ``horizon_s`` (no measurement update).

        Each mode is propagated independently with its own transition model,
        then re-combined with the *current* mode probabilities -- an
        open-loop forecast, matching how ``GPSVelocityPredictor.predict_horizon``
        is used by ``run_predictive_trial`` (predict-only, never mutates state).
        """
        h = max(float(horizon_s), 1e-6)
        x_fcst, P_fcst = [], []
        for j in range(2):
            xf, Pf = self._kf_predict(self.x[j], self.P[j], h, j)
            x_fcst.append(xf)
            P_fcst.append(Pf)
        x_comb = self.mu[0] * x_fcst[0] + self.mu[1] * x_fcst[1]
        P_comb = np.zeros((3, 3), dtype=np.float64)
        for j in range(2):
            diff = x_fcst[j] - x_comb
            P_comb += self.mu[j] * (P_fcst[j] + np.outer(diff, diff))

        v_hat = float(x_comb[1])
        v_std = float(np.sqrt(max(P_comb[1, 1], 0.0)))
        comm_doppler = self.carrier_hz * v_hat / SPEED_OF_LIGHT
        comm_doppler_std = self.carrier_hz * v_std / SPEED_OF_LIGHT
        return IMMPredictionResult(
            predicted_range_m=float(x_comb[0]),
            predicted_velocity_mps=v_hat,
            predicted_velocity_std_mps=v_std,
            predicted_comm_doppler_hz=comm_doppler,
            predicted_comm_doppler_std_hz=comm_doppler_std,
            predicted_radar_doppler_hz=2.0 * comm_doppler,
            horizon_s=h,
            mode_probabilities=tuple(float(m) for m in self.mu),
            predicted_azimuth_rad=self.last_azimuth_rad,
        )


@dataclass(frozen=True)
class IMMPredictionResult:
    """Like ``gps_predictor.PredictionResult`` but carrying forecast uncertainty
    and the {CV, CA} mode probabilities (interpretable regime confidence)."""

    predicted_range_m: float
    predicted_velocity_mps: float
    predicted_velocity_std_mps: float
    predicted_comm_doppler_hz: float
    predicted_comm_doppler_std_hz: float
    predicted_radar_doppler_hz: float
    horizon_s: float
    mode_probabilities: tuple[float, float]  # (P[CV], P[CA])
    predicted_azimuth_rad: float = 0.0


# --------------------------------------------------------------------------
# 3. Uncertainty-gated blending
# --------------------------------------------------------------------------


def confidence_weight(
    predicted_doppler_std_hz: float,
    *,
    doppler_resolution_hz: float,
    steepness: float = 2.0,
) -> float:
    """Map forecast uncertainty to a blend weight in [0, 1].

    Weight -> 1 (trust the prediction fully) when the forecast std is much
    smaller than one OTFS Doppler bin; weight -> 0 (fall back to the
    reactive baseline, i.e. no pre-compensation) when the forecast std
    approaches or exceeds a bin. A logistic saturating function keeps the
    transition smooth rather than a hard threshold, and bounds the output
    to [0, 1] by construction so the blended ramp can never overshoot a
    pure prediction or undershoot pure reactive.
    """
    ratio = predicted_doppler_std_hz / max(doppler_resolution_hz, 1e-9)
    return float(1.0 / (1.0 + (ratio**steepness)))


@dataclass(frozen=True)
class GatedPrediction:
    """Drop-in replacement for ``gps_predictor.PredictionResult`` carrying the
    *uncertainty-gated* (blended) Doppler that should actually be applied,
    while keeping the raw IMM point estimate and confidence around for
    logging/plots. Exposes exactly the two attributes
    ``run_predictive_trial``/``HighMobilityChannel.apply_with_precomp``
    consume (``predicted_comm_doppler_hz``, ``predicted_velocity_mps``), so
    it can be passed anywhere a ``PredictionResult`` is expected without
    touching ``src/simulation.py`` or ``src/channel.py`` again.
    """

    predicted_comm_doppler_hz: float  # BLENDED value actually applied to the ramp
    predicted_velocity_mps: float  # raw IMM point estimate, for bookkeeping/plots
    raw_predicted_comm_doppler_hz: float
    blend_weight: float
    predicted_velocity_std_mps: float
    mode_probabilities: tuple[float, float]
    predicted_range_m: float = 0.0
    predicted_azimuth_rad: float = 0.0


def to_gated_prediction(
    imm_result: IMMPredictionResult, *, doppler_resolution_hz: float
) -> GatedPrediction:
    """Apply :func:`uncertainty_gated_doppler` and package the result."""
    blended, weight = uncertainty_gated_doppler(
        imm_result, doppler_resolution_hz=doppler_resolution_hz
    )
    return GatedPrediction(
        predicted_comm_doppler_hz=blended,
        predicted_velocity_mps=imm_result.predicted_velocity_mps,
        raw_predicted_comm_doppler_hz=imm_result.predicted_comm_doppler_hz,
        blend_weight=weight,
        predicted_velocity_std_mps=imm_result.predicted_velocity_std_mps,
        mode_probabilities=imm_result.mode_probabilities,
        predicted_range_m=imm_result.predicted_range_m,
        predicted_azimuth_rad=imm_result.predicted_azimuth_rad,
    )


def uncertainty_gated_doppler(
    prediction: IMMPredictionResult, *, doppler_resolution_hz: float
) -> tuple[float, float]:
    """Blend the IMM's predicted one-way Doppler with the reactive baseline (0 Hz).

    Returns ``(blended_comm_doppler_hz, weight)``. ``weight`` is exposed so
    callers can log/plot confidence alongside the applied compensation --
    useful as a diagnostic figure ("compensation strength vs. GPS trace")
    that a fixed constant-velocity Kalman filter cannot produce, since it
    has no notion of its own uncertainty.
    """
    w = confidence_weight(
        prediction.predicted_comm_doppler_std_hz, doppler_resolution_hz=doppler_resolution_hz
    )
    blended = w * prediction.predicted_comm_doppler_hz
    return blended, w
