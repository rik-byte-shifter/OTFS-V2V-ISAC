"""Simulation parameters for the mmWave V2V OTFS-ISAC PHY.

Default numerology follows 3GPP NR-V2X-like 60 kHz subcarrier spacing on a
28 GHz carrier (mmWave). The Delay-Doppler (DD) grid is M delay bins by
N Doppler bins. Multipath taps follow 3GPP TR 38.901 TDL-D (LOS).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

# Speed of light (m/s), ITU-standard vacuum value used in ranging.
SPEED_OF_LIGHT: float = 299_792_458.0
# Boltzmann constant (J/K), SI exact value.
BOLTZMANN: float = 1.380649e-23

# 3GPP TR 38.901 Table 7.7.2-4 (TDL-D). Tap 1 is Ricean: a deterministic LOS
# component plus a co-located Rayleigh component. Remaining taps are Rayleigh.
# Normalized delays are scaled by the RMS delay spread (see delay_spread_s).
TDL_D_NORMALIZED_DELAY: tuple[float, ...] = (
    0.000,
    0.000,
    0.035,
    0.612,
    1.363,
    1.405,
    1.804,
    2.596,
    1.775,
    4.042,
    7.937,
    9.424,
    9.708,
    12.525,
)
TDL_D_POWER_DB: tuple[float, ...] = (
    -0.2,   # LOS component of tap 1 (K = 13.3 dB, mean tap power 0 dB)
    -13.5,  # Rayleigh component of tap 1
    -18.8,
    -21.0,
    -22.8,
    -17.9,
    -20.1,
    -21.9,
    -22.9,
    -27.8,
    -23.6,
    -24.8,
    -30.0,
    -27.7,
)
TDL_D_IS_LOS: tuple[bool, ...] = (
    True,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
)
TDL_D_K_FACTOR_DB: float = 13.3


@dataclass(frozen=True)
class SimConfig:
    """Immutable container for all PHY / Monte-Carlo parameters."""

    # --- Radio / numerology ---
    carrier_freq_hz: float = 28.0e9
    subcarrier_spacing_hz: float = 60.0e3
    n_delay_bins: int = 256  # M: subcarriers / delay bins
    n_doppler_bins: int = 64  # N: time slots / Doppler bins

    # --- Modulation ---
    qam_order: int = 16
    # Pilot energy relative to unit-power data symbols, in dB.
    # High enough that the LOS echo outruns nearby 16-QAM data after
    # fractional-Doppler spreading, including the R^{-4} vs R^{-2} disparity.
    pilot_boost_db: float = 25.0
    # --- Delay-Doppler resource allocation ---
    # Guard half-width around the embedded DD pilot (bins on each side).
    # Must exceed the CSI support plus the maximum path offset so that
    # Doppler-shifted data cannot land inside the estimator window.
    delay_guard: int = 40
    doppler_guard: int = 24
    # Extra bins of CSI support beyond the physical TDL-D / target spread
    # (captures fractional-bin sinc leakage).
    csi_delay_margin: int = 6
    csi_doppler_margin: int = 6

    # --- Target kinematics ---
    # Range and relative speed of the partner vehicle.  The same geometry
    # feeds TWO distinct links that share the transmitted OTFS frame:
    #   * monostatic radar self-echo: two-way delay 2R/c, Doppler 2 v fc/c
    #   * one-way communication path: delay R/c, Doppler v fc/c
    target_range_m: float = 45.0
    target_velocity_kmh: float = 120.0

    # --- RF front-end / link budget (3GPP UMi + radar equation) ---
    T_kelvin: float = 290.0
    noise_figure_db: float = 7.0
    tx_gain_dbi: float = 15.0
    rx_gain_dbi: float = 15.0
    target_rcs_m2: float = 50.0
    # 3GPP TR 38.901 UMi-Street Canyon LOS shadow fading (Table 7.4.1-1).
    shadow_fading_std_db: float = 4.0
    # Per-frame Bernoulli blockage of the direct V2V path.  Short-term
    # vehicle blockage probabilities of 10–20% are typical in mmWave V2V
    # measurement campaigns (e.g. Boban et al., IEEE TVT; 3GPP TR 37.885
    # geometric blockage).  Disabled for the main SNR sweep; enable for
    # the blockage-ablation figure.
    blockage_prob: float = 0.15
    nlos_extra_loss_db: float = 20.0
    blockage_enabled: bool = False

    # --- Multipath (3GPP TDL-D scaled to a highway delay spread) ---
    # Typical V2V highway RMS DS is on the order of 50-150 ns.
    delay_spread_s: float = 100.0e-9
    tdl_normalized_delay: tuple[float, ...] = TDL_D_NORMALIZED_DELAY
    tdl_power_db: tuple[float, ...] = TDL_D_POWER_DB
    tdl_is_los: tuple[bool, ...] = TDL_D_IS_LOS

    # --- Cyclic prefix ---
    # Extra samples beyond the maximum excess delay (fractional-delay margin).
    cp_margin_samples: int = 8

    # --- Monte Carlo ---
    snr_db_min: float = -10.0
    snr_db_max: float = 30.0
    snr_db_step: float = 5.0
    n_monte_carlo: int = field(
        default_factory=lambda: int(os.environ.get("OTFS_MC_TRIALS", "300"))
    )
    rng_seed: int = 2026

    # Snapshot SNR used for the Delay-Doppler heatmap figure.
    heatmap_snr_db: float = 20.0

    # --- GPS-aided predictive DFRC ---
    gps_update_rate_hz: float = 10.0
    prediction_horizon_ms: float = 100.0
    use_ml_predictor: bool = False
    ml_model_path: str = "models/gps_gru.pth"
    history_window_samples: int = 30

    # Ridge term in the DD-domain Wiener equalizer. Absorbs residual Doppler
    # ICI and TDL-D model mismatch that a finite CSI window cannot capture.
    mmse_ridge: float = 0.10
    # Iterative residual-MMSE interference cancellation (Fix 3).
    use_iterative_equalizer: bool = True
    equalizer_iterations: int = 5
    # Per-frame ridge from estimated Doppler spread (Fix 8).
    adaptive_ridge: bool = True
    # "polynomial": original single-feature closed-form curve (Fig. 6 ablation
    #   baseline; over-regularizes at high mobility).
    # "learned": scikit-learn regressor over (fd_rms, SNR, velocity), see
    #   src/adaptive.py:ridge_from_features. Falls back to "polynomial"
    #   automatically if no trained model file is present.
    adaptive_ridge_mode: str = "polynomial"
    # Optional fitted RadarBiasCalibrator pickle.  None disables correction
    # so Phase-1 Table 4 numbers stay unchanged until a model is trained.
    radar_bias_model_path: str | None = None

    # Residual self-interference after full-duplex cancellation (dB).
    # None = ideal (infinite) cancellation, matching the Phase-1 campaign.
    # A finite value (e.g. 80 dB) injects a delay-0 leakage of the transmit
    # waveform into the radar receiver.
    si_cancellation_db: float | None = None

    # Analog ULA array factor.  Off by default so Gt/Gr stay scalar 15 dBi.
    # When True, both links are multiplied by |AF(θ_true, θ_steer)|^2.
    use_array_factor: bool = False
    n_array_elements: int = 8
    element_spacing_lambda: float = 0.5

    # Hamming (7,4) FEC on the OTFS data bits.  Off by default so uncoded
    # BER tables stay comparable; enable for a coded-BER ablation.
    use_hamming_fec: bool = False

    # Phase-2: multiply the UMi gain by DeepSense unit1_pwr*_max-pwr
    # relative to the trajectory median (measured large-scale fading).
    use_measured_beam_power: bool = True

    # Optional user-provided CP length. If None, it is derived from the
    # maximum TDL-D delay so that CP >= delay spread.
    cp_len_override: int | None = None

    name: str = field(default="mmWave-V2V-OTFS-ISAC")

    # ----- Derived radio quantities -----
    @property
    def M(self) -> int:
        return self.n_delay_bins

    @property
    def N(self) -> int:
        return self.n_doppler_bins

    @property
    def bandwidth_hz(self) -> float:
        """Two-sided occupied bandwidth (Hz) under critical sampling."""
        return self.M * self.subcarrier_spacing_hz

    @property
    def sample_rate_hz(self) -> float:
        """Sampling rate (Hz). OTFS uses fs = M * Δf."""
        return self.bandwidth_hz

    @property
    def symbol_duration_s(self) -> float:
        """Useful OFDM/OTFS symbol duration T = 1/Δf (no CP)."""
        return 1.0 / self.subcarrier_spacing_hz

    @property
    def bits_per_symbol(self) -> int:
        order = self.qam_order
        if order <= 1 or (order & (order - 1)) != 0:
            raise ValueError(f"qam_order must be a power of two, got {order}.")
        return int(np.log2(order))

    @property
    def pilot_loc(self) -> tuple[int, int]:
        """Transmit Delay-Doppler pilot coordinates ``(ell, k)`` = (M/2, N/2)."""
        return (self.M // 2, self.N // 2)

    @property
    def pilot_amplitude(self) -> float:
        """Real pilot amplitude for a unit-average-power 16-QAM grid."""
        return float(10.0 ** (self.pilot_boost_db / 20.0))

    @property
    def target_velocity_mps(self) -> float:
        return self.target_velocity_kmh / 3.6

    @property
    def target_delay_s(self) -> float:
        """Two-way monostatic radar delay (s): τ = 2R/c (self-echo)."""
        return 2.0 * self.target_range_m / SPEED_OF_LIGHT

    @property
    def target_doppler_hz(self) -> float:
        """Two-way monostatic radar Doppler (Hz): ν = 2 v f_c / c."""
        return 2.0 * self.target_velocity_mps * self.carrier_freq_hz / SPEED_OF_LIGHT

    @property
    def one_way_delay_s(self) -> float:
        """One-way communication delay (s): τ = R/c (direct V2V path)."""
        return self.target_range_m / SPEED_OF_LIGHT

    @property
    def one_way_doppler_hz(self) -> float:
        """One-way communication Doppler (Hz): ν = v f_c / c."""
        return self.target_velocity_mps * self.carrier_freq_hz / SPEED_OF_LIGHT

    @property
    def delay_resolution_s(self) -> float:
        """Delay bin width Δτ = 1/B = 1/fs."""
        return 1.0 / self.sample_rate_hz

    @property
    def wavelength_m(self) -> float:
        return SPEED_OF_LIGHT / self.carrier_freq_hz

    @property
    def tx_gain_linear(self) -> float:
        return float(10.0 ** (self.tx_gain_dbi / 10.0))

    @property
    def rx_gain_linear(self) -> float:
        return float(10.0 ** (self.rx_gain_dbi / 10.0))

    @property
    def noise_figure_linear(self) -> float:
        return float(10.0 ** (self.noise_figure_db / 10.0))

    @property
    def noise_psd_w_hz(self) -> float:
        """One-sided noise PSD N_0 = k_B T F (W/Hz)."""
        return BOLTZMANN * self.T_kelvin * self.noise_figure_linear

    @property
    def thermal_noise_var(self) -> float:
        """Complex-baseband noise variance per sample: k_B T F f_s (W)."""
        return self.noise_psd_w_hz * self.sample_rate_hz

    def umi_los_path_loss_db(self, d_m: float | None = None) -> float:
        """3GPP TR 38.901 UMi LOS path loss (dB), f_c in GHz, d in meters."""
        dist = max(self.target_range_m if d_m is None else float(d_m), 1.0)
        fc_ghz = self.carrier_freq_hz / 1e9
        return float(32.4 + 21.0 * np.log10(dist) + 20.0 * np.log10(fc_ghz))

    def one_way_power_gain(
        self,
        d_m: float | None = None,
        rng: np.random.Generator | None = None,
        extra_loss_db: float = 0.0,
    ) -> float:
        """One-way comm power gain G_t G_r 10^(-(PL_UMi + shadow + extra)/10).

        ``tx_power_w_for_comm_snr`` must call this *without* ``rng`` so P_tx
        is set from the mean UMi gain and the SNR axis stays well-defined.
        Shadow fading and blockage are applied only in the channel draw.
        """
        pl_lin = 10.0 ** (-self.umi_los_path_loss_db(d_m) / 10.0)
        shadow_db = 0.0
        if rng is not None and self.shadow_fading_std_db > 0.0:
            shadow_db = float(rng.normal(0.0, self.shadow_fading_std_db))
        atten = 10.0 ** (-(shadow_db + extra_loss_db) / 10.0)
        return self.tx_gain_linear * self.rx_gain_linear * pl_lin * atten

    def radar_power_gain(
        self,
        d_m: float | None = None,
        extra_loss_db: float = 0.0,
    ) -> float:
        """Two-way monostatic radar power gain from the radar equation.

        Idealization: ego-vehicle full-duplex receiver after perfect
        self-interference cancellation, listening to its own pilot
        reflected off the partner vehicle (R^{-4}, RCS).
        """
        rng = max(self.target_range_m if d_m is None else float(d_m), 1.0)
        numerator = (
            self.tx_gain_linear
            * self.rx_gain_linear
            * (self.wavelength_m ** 2)
            * self.target_rcs_m2
        )
        denominator = ((4.0 * np.pi) ** 3) * (rng ** 4)
        atten = 10.0 ** (-extra_loss_db / 10.0)
        return float(numerator / denominator) * atten

    def tx_power_w_for_comm_snr(self, snr_db: float, range_m: float | None = None) -> float:
        """P_tx (W) such that one-way UMi LOS SNR equals ``snr_db``.

        Pass ``range_m`` to size power from a *forecast* or lag-1 range.
        The channel fade still uses the config's true ``target_range_m``.
        """
        snr_lin = 10.0 ** (float(snr_db) / 10.0)
        gain = self.one_way_power_gain(d_m=range_m)
        return float(snr_lin * self.thermal_noise_var / max(gain, 1e-30))

    def radar_snr_db_for_comm_snr(self, snr_db: float) -> float:
        """Radar SNR (dB) implied by the same P_tx that yields ``snr_db`` comm SNR."""
        p_tx = self.tx_power_w_for_comm_snr(snr_db)
        radar_lin = p_tx * self.radar_power_gain() / max(self.thermal_noise_var, 1e-30)
        return float(10.0 * np.log10(max(radar_lin, 1e-30)))

    @property
    def comm_max_excess_delay_s(self) -> float:
        """Longest one-way TDL-D delay on the communication link (s)."""
        max_norm = max(self.tdl_normalized_delay) if self.tdl_normalized_delay else 0.0
        return self.one_way_delay_s + max_norm * self.delay_spread_s

    @property
    def max_excess_delay_s(self) -> float:
        """CP must cover the slower of the two receivers (radar echo vs comm TDL-D)."""
        return max(self.target_delay_s, self.comm_max_excess_delay_s)

    @property
    def cp_len(self) -> int:
        """Cyclic prefix length in samples (>= maximum excess delay)."""
        if self.cp_len_override is not None:
            return int(self.cp_len_override)
        needed = int(np.ceil(self.max_excess_delay_s * self.sample_rate_hz))
        return max(16, needed + self.cp_margin_samples)

    @property
    def csi_delay_span(self) -> int:
        """Causal delay support (bins) for *communication* CSI (one-way + TDL-D)."""
        l_max = int(np.ceil(self.comm_max_excess_delay_s * self.sample_rate_hz))
        return min(self.delay_guard - 2, l_max + self.csi_delay_margin)

    @property
    def csi_doppler_span(self) -> int:
        """Two-sided Doppler support (bins) for *communication* CSI (one-way)."""
        k_max = abs(self.one_way_doppler_hz) / max(self.doppler_resolution_hz, 1e-18)
        span = int(np.ceil(1.25 * k_max)) + self.csi_doppler_margin
        return min(self.doppler_guard - 4, max(span, 4))

    @property
    def radar_delay_span(self) -> int:
        """Causal delay support (bins) for *radar* peak search (two-way echo)."""
        l_max = int(np.ceil(self.target_delay_s * self.sample_rate_hz))
        return min(self.delay_guard - 2, l_max + self.csi_delay_margin)

    @property
    def radar_doppler_span(self) -> int:
        """Two-sided Doppler support (bins) for *radar* peak search (two-way)."""
        k_max = abs(self.target_doppler_hz) / max(self.doppler_resolution_hz, 1e-18)
        span = int(np.ceil(1.25 * k_max)) + self.csi_doppler_margin
        return min(self.doppler_guard - 4, max(span, 4))

    @property
    def samples_per_timeslot(self) -> int:
        return self.M + self.cp_len

    @property
    def n_time_samples(self) -> int:
        return self.N * self.samples_per_timeslot

    @property
    def doppler_resolution_hz(self) -> float:
        """Doppler bin width after CP-OFDM OTFS: Δν = fs / (N (M + N_cp)).

        The SFFT sees a linear phase progression across the N time slots. With
        a cyclic prefix the slot stride is (M + N_cp) samples, not M.
        """
        return self.sample_rate_hz / (self.N * self.samples_per_timeslot)

    @property
    def range_resolution_m(self) -> float:
        """Two-way radar range corresponding to one delay bin: c / (2 B)."""
        return SPEED_OF_LIGHT * self.delay_resolution_s / 2.0

    @property
    def velocity_resolution_mps(self) -> float:
        """Two-way radar velocity corresponding to one Doppler bin."""
        return SPEED_OF_LIGHT * self.doppler_resolution_hz / (2.0 * self.carrier_freq_hz)

    @property
    def frame_duration_s(self) -> float:
        return self.n_time_samples / self.sample_rate_hz

    @property
    def prediction_horizon_s(self) -> float:
        return self.prediction_horizon_ms * 1e-3

    @property
    def snr_db_values(self) -> NDArray[np.float64]:
        stop = self.snr_db_max + 0.5 * self.snr_db_step
        return np.arange(self.snr_db_min, stop, self.snr_db_step, dtype=np.float64)

    @property
    def tdl_power_linear(self) -> NDArray[np.float64]:
        return np.asarray(10.0 ** (np.asarray(self.tdl_power_db) / 10.0), dtype=np.float64)

    def comm_path_delays_s(self) -> NDArray[np.float64]:
        """Absolute delays (s) of every TDL-D tap on the one-way comm link."""
        extra = np.asarray(self.tdl_normalized_delay, dtype=np.float64) * self.delay_spread_s
        return extra + self.one_way_delay_s

    def path_delays_s(self) -> NDArray[np.float64]:
        """Alias for :meth:`comm_path_delays_s` (TDL-D lives on the comm link)."""
        return self.comm_path_delays_s()

    def path_delays_samples(self) -> NDArray[np.float64]:
        return self.path_delays_s() * self.sample_rate_hz

    def summary(self) -> str:
        """Human-readable parameter dump for the console log."""
        radar_k = self.target_doppler_hz / self.doppler_resolution_hz
        radar_l = self.target_delay_s / self.delay_resolution_s
        comm_k = self.one_way_doppler_hz / self.doppler_resolution_hz
        comm_l = self.one_way_delay_s / self.delay_resolution_s
        lines = [
            f"Configuration: {self.name}",
            f"  Carrier          : {self.carrier_freq_hz / 1e9:.2f} GHz",
            f"  Bandwidth        : {self.bandwidth_hz / 1e6:.3f} MHz  (M={self.M}, df={self.subcarrier_spacing_hz/1e3:.1f} kHz)",
            f"  OTFS grid        : M={self.M} delay  x  N={self.N} Doppler",
            f"  CP length        : {self.cp_len} samples ({self.cp_len / self.sample_rate_hz * 1e6:.2f} us)",
            f"  Frame duration   : {self.frame_duration_s * 1e3:.3f} ms",
            f"  Target           : {self.target_range_m:.1f} m @ {self.target_velocity_kmh:.1f} km/h "
            f"({self.target_velocity_mps:.2f} m/s)",
            f"  COMM one-way     : delay {self.one_way_delay_s * 1e9:.2f} ns ({comm_l:.3f} bins), "
            f"Doppler {self.one_way_doppler_hz:.1f} Hz ({comm_k:.3f} bins)",
            f"  RADAR two-way    : delay {self.target_delay_s * 1e9:.2f} ns ({radar_l:.3f} bins), "
            f"Doppler {self.target_doppler_hz:.1f} Hz ({radar_k:.3f} bins)",
            f"  Range res.       : {self.range_resolution_m:.2f} m / bin  (sub-bin interpolation used)",
            f"  Velocity res.    : {self.velocity_resolution_mps:.3f} m/s / bin",
            f"  Delay spread DS  : {self.delay_spread_s * 1e9:.1f} ns  ({len(self.tdl_power_db)} TDL-D taps on COMM)",
            f"  UMi LOS PL       : {self.umi_los_path_loss_db():.1f} dB @ {self.target_range_m:.1f} m (one-way comm)",
            f"  Radar RCS        : {self.target_rcs_m2:.1f} m^2, Gt/Gr={self.tx_gain_dbi:.1f}/{self.rx_gain_dbi:.1f} dBi",
            f"  Shadow / block   : sigma_SF={self.shadow_fading_std_db:.1f} dB, "
            f"blockage={'ON' if self.blockage_enabled else 'OFF'} "
            f"(p={self.blockage_prob:.2f}, extra={self.nlos_extra_loss_db:.0f} dB)",
            f"  Noise            : NF={self.noise_figure_db:.1f} dB, T={self.T_kelvin:.0f} K, "
            f"N0*fs={self.thermal_noise_var:.3e} W",
            f"  P_tx @ 20 dB SNR : {self.tx_power_w_for_comm_snr(20.0):.3e} W, "
            f"radar SNR={self.radar_snr_db_for_comm_snr(20.0):.1f} dB",
            f"  Pilot            : loc={self.pilot_loc}, boost={self.pilot_boost_db:.1f} dB, "
            f"guard=+/-{self.delay_guard} delay / +/-{self.doppler_guard} Doppler",
            f"  CSI comm         : delay 0..{self.csi_delay_span} / Doppler +/-{self.csi_doppler_span}",
            f"  CSI radar        : delay 0..{self.radar_delay_span} / Doppler +/-{self.radar_doppler_span}",
            f"  Equalizer        : iterative={self.use_iterative_equalizer} "
            f"(N={self.equalizer_iterations}), ridge={self.mmse_ridge:.3f}, "
            f"adaptive_ridge={self.adaptive_ridge} ({self.adaptive_ridge_mode}), "
            f"Hamming FEC={self.use_hamming_fec}",
            f"  Sensing extras   : SI={self.si_cancellation_db} dB, "
            f"array_factor={self.use_array_factor} (N={self.n_array_elements}), "
            f"measured_pwr={self.use_measured_beam_power}",
            f"  Monte Carlo      : {self.n_monte_carlo} frames x SNR {self.snr_db_min:.0f} to {self.snr_db_max:.0f} dB",
        ]
        return "\n".join(lines)


# Default experiment used by main.py
CONFIG = SimConfig()
