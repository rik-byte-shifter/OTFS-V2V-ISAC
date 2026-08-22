"""High-mobility V2V multipath: separate monostatic-radar and one-way-comm links.

The two receivers share the same transmitted OTFS frame and the same P_tx,
but they are physically distinct:

* RADAR (ego full-duplex, SI-cancelled — an idealization): a single LOS
  self-echo with two-way kinematics τ = 2R/c, ν = 2 v f_c / c and an
  R^{-4} radar-equation voltage gain.
* COMMUNICATION (partner vehicle): 3GPP TDL-D around the *one-way* direct
  path τ = R/c, ν = v f_c / c, with UMi-LOS R^{-2} path loss.

Each receiver adds independent thermal noise k_B T F f_s.

The discrete-time model for P paths at one receiver is

    r[q] = Σ_{i=0}^{P-1}  α_i  s(t_q - τ_i)  exp(j 2π ν_i t_q)  +  w[q]
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.fft import fft, fftfreq, ifft

from src.array_factor import ula_power_gain
from src.config import SPEED_OF_LIGHT, SimConfig
from src.gps_predictor import apply_doppler_precompensation

ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]


def _fractional_delay_linear(x: ComplexArray, delay_samples: float) -> ComplexArray:
    """Delay ``x`` by a (possibly fractional) number of samples.

    Reference single-path implementation used for identity tests.  Monte Carlo
    fading goes through :meth:`HighMobilityChannel.apply_fading` instead.
    """
    if delay_samples < 0.0:
        raise ValueError("delay_samples must be non-negative.")
    n = x.size
    n_pad = int(np.ceil(delay_samples)) + 16
    x_ext = np.concatenate(
        [
            np.zeros(n_pad, dtype=np.complex128),
            x.astype(np.complex128, copy=False),
            np.zeros(n_pad, dtype=np.complex128),
        ]
    )
    freqs = fftfreq(x_ext.size)
    x_del = ifft(fft(x_ext) * np.exp(-1j * 2.0 * np.pi * freqs * delay_samples))
    start = n_pad
    return x_del[start : start + n].astype(np.complex128, copy=False)


def _complex_awgn(shape: tuple[int, ...] | int, variance: float, rng: np.random.Generator) -> ComplexArray:
    """Unitary complex AWGN: E[|w|^2] = ``variance`` (I/Q each variance/2)."""
    sigma = np.sqrt(max(variance, 0.0) / 2.0)
    n = rng.standard_normal(shape) + 1j * rng.standard_normal(shape)
    return (sigma * n).astype(np.complex128)


def scale_to_tx_power(s: ComplexArray, p_tx_w: float) -> ComplexArray:
    """Scale a unit-energy baseband waveform so E[|s|^2] = ``p_tx_w`` watts."""
    avg = float(np.mean(np.abs(s) ** 2))
    if avg <= 0.0:
        raise RuntimeError("Transmit waveform has zero power.")
    return (s * np.sqrt(p_tx_w / avg)).astype(np.complex128, copy=False)


@dataclass
class ChannelRealization:
    """One draw of the *two* physically distinct V2V links.

    Gains are **unit-P_tx voltage gains** (path amplitude for 1 W transmit).
    Physical received power is obtained by scaling the waveform to P_tx first.

    Radar tap models the ego vehicle's own receiver picking up its transmitted
    pilot reflected off the target vehicle (self-interference-cancelled
    full-duplex sensing).  Perfect SI cancellation is an idealization.
    """

    radar_gains: ComplexArray
    radar_delays_s: RealArray
    radar_delays_samples: RealArray
    radar_dopplers_hz: RealArray
    comm_gains: ComplexArray
    comm_delays_s: RealArray
    comm_delays_samples: RealArray
    comm_dopplers_hz: RealArray
    comm_is_los: NDArray[np.bool_]
    blocked: bool = False
    p_tx_w: float = 0.0
    comm_snr_db: float = 0.0
    radar_snr_db: float = 0.0
    extra_loss_db: float = 0.0
    shadow_db: float = 0.0
    azimuth_true_rad: float = 0.0
    azimuth_steer_rad: float = 0.0
    array_power_gain: float = 1.0


class HighMobilityChannel:
    """Time-varying multipath channel with a physical link budget and thermal noise."""

    def __init__(self, config: SimConfig) -> None:
        self.cfg = config

    def realize(
        self,
        rng: np.random.Generator,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> ChannelRealization:
        """Draw the radar self-echo and the one-way TDL-D communication taps.

        Shadow fading (and optional blockage) is a single per-frame draw
        shared by both links: they observe the same geometry.  P_tx is
        *not* computed here; it is applied in :meth:`apply`.

        ``extra_loss_db`` is added on top of shadow/blockage (used for
        DeepSense ``unit1_pwr*_max-pwr`` relative fading).
        """
        cfg = self.cfg
        blocked = False
        block_loss_db = 0.0
        if cfg.blockage_enabled:
            blocked = bool(rng.random() < cfg.blockage_prob)
            if blocked:
                block_loss_db = float(cfg.nlos_extra_loss_db)

        shadow_db = 0.0
        if cfg.shadow_fading_std_db > 0.0:
            shadow_db = float(rng.normal(0.0, cfg.shadow_fading_std_db))
        link_loss_db = shadow_db + block_loss_db + float(extra_loss_db)

        az_true = 0.0 if azimuth_true_rad is None else float(azimuth_true_rad)
        az_steer = az_true if azimuth_steer_rad is None else float(azimuth_steer_rad)
        af = 1.0
        if cfg.use_array_factor:
            af = ula_power_gain(
                az_true,
                az_steer,
                n_elements=cfg.n_array_elements,
                d_over_lambda=cfg.element_spacing_lambda,
            )
            # Same ULA on both ends: one-way power ~ AF_tx * AF_rx = AF^2.
            af = af * af

        # --- Radar self-echo (two-way, R^{-4}) --------------------------------
        # Idealization: SI-cancelled full-duplex monostatic sensing, unless
        # ``si_cancellation_db`` is finite (leakage added in :meth:`apply`).
        g_radar = np.sqrt(cfg.radar_power_gain(extra_loss_db=link_loss_db) * af)
        radar_phase = rng.uniform(0.0, 2.0 * np.pi)
        radar_gains = np.array([g_radar * np.exp(1j * radar_phase)], dtype=np.complex128)
        radar_delays_s = np.array([cfg.target_delay_s], dtype=np.float64)
        radar_dopplers = np.array([cfg.target_doppler_hz], dtype=np.float64)

        # --- Communication TDL-D (one-way, R^{-2}) ---------------------------
        powers = cfg.tdl_power_linear.copy()
        n_paths = powers.size
        comm_delays_s = cfg.comm_path_delays_s()
        g_comm = np.sqrt(cfg.one_way_power_gain(extra_loss_db=link_loss_db) * af)
        comm_dopplers = np.empty(n_paths, dtype=np.float64)
        comm_gains = np.empty(n_paths, dtype=np.complex128)
        is_los = np.asarray(cfg.tdl_is_los, dtype=bool)
        tap_delay_norm = np.asarray(cfg.tdl_normalized_delay, dtype=np.float64)
        nu_max = cfg.one_way_doppler_hz

        for i in range(n_paths):
            colocated = bool(is_los[i]) or abs(float(tap_delay_norm[i])) < 1e-12
            if colocated:
                comm_dopplers[i] = cfg.one_way_doppler_hz
            else:
                theta = rng.uniform(0.0, 2.0 * np.pi)
                comm_dopplers[i] = nu_max * np.cos(theta)

            if is_los[i]:
                phase = rng.uniform(0.0, 2.0 * np.pi)
                comm_gains[i] = g_comm * np.sqrt(powers[i]) * np.exp(1j * phase)
            else:
                cn = (rng.standard_normal() + 1j * rng.standard_normal()) / np.sqrt(2.0)
                comm_gains[i] = g_comm * np.sqrt(powers[i]) * cn

        return ChannelRealization(
            radar_gains=radar_gains,
            radar_delays_s=radar_delays_s,
            radar_delays_samples=radar_delays_s * cfg.sample_rate_hz,
            radar_dopplers_hz=radar_dopplers,
            comm_gains=comm_gains,
            comm_delays_s=comm_delays_s,
            comm_delays_samples=comm_delays_s * cfg.sample_rate_hz,
            comm_dopplers_hz=comm_dopplers,
            comm_is_los=is_los,
            blocked=blocked,
            extra_loss_db=link_loss_db,
            shadow_db=shadow_db,
            azimuth_true_rad=az_true,
            azimuth_steer_rad=az_steer,
            array_power_gain=af,
        )

    def apply_fading(
        self,
        s: ComplexArray,
        gains: ComplexArray,
        delays_samples: RealArray,
        dopplers_hz: RealArray,
    ) -> ComplexArray:
        """Apply the noiseless linear time-varying multipath operator to ``s``.

        All path delays share one FFT: a phase-shift matrix implements
        ``exp(-j 2π f τ_i)``, then one IFFT and a time-domain Doppler mix.
        """
        cfg = self.cfg
        delays = np.asarray(delays_samples, dtype=np.float64)
        gains_a = np.asarray(gains, dtype=np.complex128)
        dopplers = np.asarray(dopplers_hz, dtype=np.float64)
        n_paths = int(gains_a.size)
        n = int(s.size)
        if n_paths == 0:
            return np.zeros(n, dtype=np.complex128)
        if np.any(delays < 0.0):
            raise ValueError("Path delays must be non-negative.")

        max_delay = float(np.max(delays)) if delays.size else 0.0
        n_pad = int(np.ceil(max_delay)) + 16
        s_ext = np.concatenate(
            [
                np.zeros(n_pad, dtype=np.complex128),
                np.asarray(s, dtype=np.complex128),
                np.zeros(n_pad, dtype=np.complex128),
            ]
        )
        spec = fft(s_ext)
        freqs = fftfreq(s_ext.size)
        phase = np.exp(-1j * 2.0 * np.pi * freqs[:, None] * delays[None, :])
        delayed_ext = ifft(spec[:, None] * phase * gains_a[None, :], axis=0)
        delayed = delayed_ext[n_pad : n_pad + n, :]

        t = np.arange(n, dtype=np.float64) / cfg.sample_rate_hz
        delayed *= np.exp(1j * 2.0 * np.pi * t[:, None] * dopplers[None, :])
        return np.sum(delayed, axis=1).astype(np.complex128, copy=False)

    def _add_si_leakage(self, r_radar_clean: ComplexArray, s_phys: ComplexArray) -> ComplexArray:
        """Add residual full-duplex self-interference at delay 0.

        ``si_cancellation_db`` is the power suppression relative to P_tx.
        None means ideal (no leakage).
        """
        db = self.cfg.si_cancellation_db
        if db is None:
            return r_radar_clean
        leak = 10.0 ** (-float(db) / 20.0)
        return (r_radar_clean + leak * s_phys).astype(np.complex128, copy=False)

    def add_awgn(
        self,
        r_noiseless: ComplexArray,
        rng: np.random.Generator,
        noise_var: float | None = None,
    ) -> tuple[ComplexArray, float]:
        """Add complex AWGN at the thermal noise floor k_B T F f_s.

        Variance does **not** depend on received-signal power.
        """
        variance = float(self.cfg.thermal_noise_var if noise_var is None else noise_var)
        noise = _complex_awgn(r_noiseless.shape, variance, rng)
        return r_noiseless + noise, variance

    def apply(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        realization: ChannelRealization | None = None,
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """Scale to P_tx, fade both links, add independent thermal noise.

        ``snr_db`` is the *mean* one-way UMi communication SNR used to choose
        P_tx (shadowing/blockage are not folded into P_tx).  Pass ``p_tx_w``
        to freeze transmit power (Phase-2 ``fixed_ptx`` mode).

        Returns
        -------
        r_comm, r_radar, noise_variance, realization
        """
        if realization is None:
            realization = self.realize(
                rng,
                extra_loss_db=extra_loss_db,
                azimuth_true_rad=azimuth_true_rad,
                azimuth_steer_rad=azimuth_steer_rad,
            )
        p_tx = float(p_tx_w) if p_tx_w is not None else self.cfg.tx_power_w_for_comm_snr(snr_db)
        s_phys = scale_to_tx_power(s, p_tx)

        r_comm_clean = self.apply_fading(
            s_phys,
            realization.comm_gains,
            realization.comm_delays_samples,
            realization.comm_dopplers_hz,
        )
        r_radar_clean = self.apply_fading(
            s_phys,
            realization.radar_gains,
            realization.radar_delays_samples,
            realization.radar_dopplers_hz,
        )
        r_radar_clean = self._add_si_leakage(r_radar_clean, s_phys)
        r_comm, noise_var = self.add_awgn(r_comm_clean, rng)
        r_radar, _ = self.add_awgn(r_radar_clean, rng)

        comm_pwr = float(np.sum(np.abs(realization.comm_gains) ** 2)) * p_tx
        radar_pwr = float(np.sum(np.abs(realization.radar_gains) ** 2)) * p_tx
        realization.p_tx_w = p_tx
        realization.comm_snr_db = float(10.0 * np.log10(max(comm_pwr / max(noise_var, 1e-30), 1e-30)))
        realization.radar_snr_db = float(10.0 * np.log10(max(radar_pwr / max(noise_var, 1e-30), 1e-30)))
        return r_comm, r_radar, noise_var, realization

    def apply_with_precomp(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        predicted_comm_doppler_hz: float,
        realization: ChannelRealization | None = None,
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """Apply GPS-based time-domain Doppler pre-compensation before fading.

        A *single* transmitter-side ramp at the predicted **one-way** Doppler
        ``f̂_D`` is applied to the waveform before it is split into the two
        physically distinct receive branches (see module docstring).  The
        comm branch (true Doppler ``f_D``) therefore observes residual
        ``f_D − f̂_D`` (correctly nulled when the forecast is exact), but the
        radar branch (true Doppler ``2 f_D``, since it is a two-way echo)
        observes residual ``2 f_D − f̂_D``, **not** ``2 f_D − 2 f̂_D`` — a
        single one-way ramp cannot null a two-way echo.  This asymmetry is
        Eq. (19)/(18) of the technical report.  Two ways to handle it
        downstream:

        1. Keep this method and pass ``doppler_offset_hz=f̂_D`` to
           :func:`src.isac_estimator.estimate_radar_parameters` on the radar
           grid it returns, which algebraically undoes the mismatch
           (``(2 f_D − f̂_D) + f̂_D = 2 f_D``) after the fact.
        2. Use :meth:`apply_with_split_precomp` instead, which pre-rotates
           the radar branch by the full two-way ``2 f̂_D``.  The estimator
           must then add the same known ramp back
           (``doppler_offset_hz=2 f̂_D``).
        """
        compensated = apply_doppler_precompensation(
            np.asarray(s, dtype=np.complex128),
            self.cfg.sample_rate_hz,
            float(predicted_comm_doppler_hz),
        )
        return self.apply(
            compensated,
            snr_db,
            rng,
            realization=realization,
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
        )

    def apply_with_split_precomp(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        predicted_comm_doppler_hz: float,
        realization: ChannelRealization | None = None,
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """GPS-predictive pre-compensation with *branch-matched* Doppler ramps.

        Unlike :meth:`apply_with_precomp`, which applies one shared one-way
        ramp before the signal is split, this method pre-rotates the
        waveform that feeds the **comm** receiver by ``-f̂_D`` and the
        waveform that feeds the **radar** receiver by ``-2 f̂_D`` (the
        predicted *two-way* Doppler).  When the forecast is exact this nulls
        both residuals directly:

            comm  residual = f_D − f̂_D        → 0
            radar residual = 2 f_D − 2 f̂_D    → 0

        Because the radar residual is then ``2 f_D − 2 f̂_D`` rather than
        the true two-way Doppler, callers **must** pass
        ``doppler_offset_hz = 2 f̂_D`` to
        :func:`src.isac_estimator.estimate_radar_parameters`.  Skipping that
        add-back silently zeros the radar's velocity reading whenever the
        GPS forecast is accurate.

        Physically this models a transmitter that knows which chain it is
        pre-compensating for (e.g. a monostatic radar with a digitally
        generated local-oscillator offset on the self-echo path).
        """
        cfg = self.cfg
        s_arr = np.asarray(s, dtype=np.complex128)
        comm_ramped = apply_doppler_precompensation(
            s_arr, cfg.sample_rate_hz, float(predicted_comm_doppler_hz)
        )
        radar_ramped = apply_doppler_precompensation(
            s_arr, cfg.sample_rate_hz, 2.0 * float(predicted_comm_doppler_hz)
        )

        if realization is None:
            realization = self.realize(
                rng,
                extra_loss_db=extra_loss_db,
                azimuth_true_rad=azimuth_true_rad,
                azimuth_steer_rad=azimuth_steer_rad,
            )
        p_tx = float(p_tx_w) if p_tx_w is not None else cfg.tx_power_w_for_comm_snr(snr_db)
        comm_phys = scale_to_tx_power(comm_ramped, p_tx)
        radar_phys = scale_to_tx_power(radar_ramped, p_tx)

        r_comm_clean = self.apply_fading(
            comm_phys,
            realization.comm_gains,
            realization.comm_delays_samples,
            realization.comm_dopplers_hz,
        )
        r_radar_clean = self.apply_fading(
            radar_phys,
            realization.radar_gains,
            realization.radar_delays_samples,
            realization.radar_dopplers_hz,
        )
        r_radar_clean = self._add_si_leakage(r_radar_clean, radar_phys)
        r_comm, noise_var = self.add_awgn(r_comm_clean, rng)
        r_radar, _ = self.add_awgn(r_radar_clean, rng)

        comm_pwr = float(np.sum(np.abs(realization.comm_gains) ** 2)) * p_tx
        radar_pwr = float(np.sum(np.abs(realization.radar_gains) ** 2)) * p_tx
        realization.p_tx_w = p_tx
        realization.comm_snr_db = float(10.0 * np.log10(max(comm_pwr / max(noise_var, 1e-30), 1e-30)))
        realization.radar_snr_db = float(10.0 * np.log10(max(radar_pwr / max(noise_var, 1e-30), 1e-30)))
        return r_comm, r_radar, noise_var, realization

    def apply_with_unified_precomp(
        self,
        s: ComplexArray,
        snr_db: float,
        rng: np.random.Generator,
        forecast,
        *,
        azimuth_true_rad: float | None = None,
        azimuth_steer_rad: float | None = None,
        precomp_mode: str = "split",
        p_tx_policy: str = "predicted",
        p_tx_w: float | None = None,
        extra_loss_db: float = 0.0,
    ) -> tuple[ComplexArray, ComplexArray, float, ChannelRealization]:
        """Actuate beam, power, and Doppler from a kinematic forecast.

        Geometry (delays, true Doppler, path loss, ``azimuth_true_rad``) still
        comes from this channel's true ``SimConfig``.  The forecast only sets
        TX policy: ULA steer, optional P_tx from ``predicted_range_m``, and
        the existing split/shared Doppler ramps.
        """
        steer = (
            float(azimuth_steer_rad)
            if azimuth_steer_rad is not None
            else float(getattr(forecast, "predicted_azimuth_rad", 0.0))
        )
        if p_tx_w is None:
            if p_tx_policy == "predicted":
                r_hat = float(getattr(forecast, "predicted_range_m", self.cfg.target_range_m))
                p_tx_w = self.cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_hat)
            elif p_tx_policy == "oracle":
                p_tx_w = self.cfg.tx_power_w_for_comm_snr(snr_db)
            else:
                raise ValueError(f"Unknown p_tx_policy: {p_tx_policy!r}")
        fd = float(getattr(forecast, "predicted_comm_doppler_hz", 0.0))
        kwargs = dict(
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=steer,
            p_tx_w=p_tx_w,
        )
        if precomp_mode in {"none", "off"}:
            return self.apply(s, snr_db, rng, **kwargs)
        if precomp_mode == "split":
            return self.apply_with_split_precomp(
                s, snr_db, rng, predicted_comm_doppler_hz=fd, **kwargs
            )
        if precomp_mode == "shared":
            return self.apply_with_precomp(
                s, snr_db, rng, predicted_comm_doppler_hz=fd, **kwargs
            )
        raise ValueError(f"Unknown precomp_mode: {precomp_mode!r}")

    @staticmethod
    def true_target_state(config: SimConfig) -> tuple[float, float]:
        """Ground-truth (range_m, velocity_mps) of the radar target."""
        return config.target_range_m, config.target_velocity_mps


def two_way_range_m(delay_s: float) -> float:
    """Convert two-way delay (s) to range (m): R = c τ / 2."""
    return SPEED_OF_LIGHT * delay_s / 2.0


def two_way_velocity_mps(doppler_hz: float, carrier_hz: float) -> float:
    """Convert two-way Doppler (Hz) to relative speed (m/s): v = c ν / (2 f_c)."""
    return SPEED_OF_LIGHT * doppler_hz / (2.0 * carrier_hz)
