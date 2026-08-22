"""Monte Carlo driver: BER and radar RMSE versus SNR for OTFS-ISAC."""

from __future__ import annotations

import time
from dataclasses import dataclass, field, replace
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from src.adaptive import estimate_doppler_spread, ridge_from_doppler_spread, ridge_from_features
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.dataset_loader import get_deepsense_kinematics
from src.fec import decode_hamming74
from src.gps_predictor import PredictionResult
from src.isac_estimator import (
    RadarEstimate,
    crlb_range_velocity,
    equalize_and_demodulate,
    estimate_dd_channel,
    estimate_radar_parameters,
)
from src.ofdm_baseline import OFDMDemodulator, OFDMModulator, equalize_ofdm
from src.otfs_modem import ComplexArray, OTFSDemodulator, OTFSModulator, TransmitFrame
from src.tracker import ConstantVelocityKalmanFilter

_bias_calibrator_cache: dict[str, object] = {}


@dataclass
class TrialRecord:
    """Metrics from a single transmitted OTFS frame."""

    ber: float
    n_bit_errors: int
    n_bits: int
    range_error_m: float
    velocity_error_mps: float
    radar: RadarEstimate
    comm_snr_db: float = 0.0
    radar_snr_db: float = 0.0
    blocked: bool = False
    doppler_spread_hz: float = 0.0
    ridge_used: float = 0.0


@dataclass
class SimulationResults:
    """Aggregated Monte Carlo curves plus a representative DD snapshot."""

    snr_db: NDArray[np.float64]
    ber: NDArray[np.float64]
    range_rmse_m: NDArray[np.float64]
    velocity_rmse_mps: NDArray[np.float64]
    n_bits_per_snr: NDArray[np.int_]
    n_trials: int
    snapshot_dd: ComplexArray | None = None
    snapshot_tx: TransmitFrame | None = None
    elapsed_s: float = 0.0
    extra: dict[str, NDArray[np.float64]] = field(default_factory=dict)
    range_mae_m: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    velocity_mae_mps: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    range_iqr_m: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    velocity_iqr_mps: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    ber_ci_low: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    ber_ci_high: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )
    fraction_blocked: NDArray[np.float64] = field(
        default_factory=lambda: np.zeros(0, dtype=np.float64)
    )


@dataclass
class EmpiricalResult:
    """Phase-2 DeepSense replay: raw radar, Kalman track, and per-frame SNRs."""

    true_ranges_m: NDArray[np.float64]
    estimated_ranges_m: NDArray[np.float64]
    tracked_ranges_m: NDArray[np.float64]
    true_velocities_mps: NDArray[np.float64]
    estimated_velocities_mps: NDArray[np.float64]
    tracked_velocities_mps: NDArray[np.float64]
    timestamps_s: NDArray[np.float64]
    comm_snr_db: NDArray[np.float64]
    radar_snr_db: NDArray[np.float64]
    dt_s: NDArray[np.float64]


@dataclass
class PredictiveTrialRecord(TrialRecord):
    """Trial metrics augmented with predictive-Doppler bookkeeping."""

    predicted_comm_doppler_hz: float = 0.0
    true_comm_doppler_hz: float = 0.0
    residual_comm_doppler_hz: float = 0.0
    predicted_velocity_mps: float = 0.0
    true_velocity_mps: float = 0.0
    prediction_error_mps: float = 0.0


def wilson_interval(
    n_errors: float,
    n_bits: float,
    z: float = 1.96,
) -> tuple[float, float]:
    """Wilson score 95% confidence interval for a binomial proportion (BER)."""
    n = max(float(n_bits), 1.0)
    p = float(n_errors) / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = z * np.sqrt((p * (1.0 - p) / n) + z2 / (4.0 * n * n)) / denom
    return float(max(0.0, center - half)), float(min(1.0, center + half))


def _error_stats(errors: NDArray[np.float64]) -> tuple[float, float, float]:
    """Return (RMSE, median abs error, IQR) of a signed error vector."""
    if errors.size == 0:
        return 0.0, 0.0, 0.0
    rmse = float(np.sqrt(np.mean(errors ** 2)))
    mae = float(np.median(np.abs(errors)))
    q75, q25 = np.percentile(errors, [75.0, 25.0])
    return rmse, mae, float(q75 - q25)


def _select_ridge(cfg: SimConfig, fd_rms_hz: float, snr_db: float) -> float:
    """Dispatch to the fixed, polynomial, or learned adaptive-ridge rule."""
    if not cfg.adaptive_ridge:
        return float(cfg.mmse_ridge)
    mode = getattr(cfg, "adaptive_ridge_mode", "polynomial")
    if mode == "learned":
        return ridge_from_features(fd_rms_hz, snr_db, cfg.target_velocity_kmh)
    return ridge_from_doppler_spread(fd_rms_hz)


def _maybe_correct_radar(radar: RadarEstimate, cfg: SimConfig, snr_db: float) -> RadarEstimate:
    """Apply an optional fitted RadarBiasCalibrator if a model path is set."""
    path = getattr(cfg, "radar_bias_model_path", None)
    if not path:
        return radar
    from src.bias_calibration import RadarBiasCalibrator

    cal = _bias_calibrator_cache.get(path)
    if cal is None:
        cal = RadarBiasCalibrator.load(path)
        _bias_calibrator_cache[path] = cal
    if not getattr(cal, "_fitted", False):
        return radar
    return cal.correct(radar, snr_db=float(snr_db))


def run_single_trial(
    modulator: OTFSModulator,
    demodulator: OTFSDemodulator,
    channel: HighMobilityChannel,
    snr_db: float,
    rng: np.random.Generator,
    config: SimConfig | None = None,
    p_tx_w: float | None = None,
    extra_loss_db: float = 0.0,
    azimuth_true_rad: float | None = None,
    azimuth_steer_rad: float | None = None,
) -> tuple[TrialRecord, TransmitFrame, ComplexArray]:
    """One full PHY cycle: modulate, fade both links, estimate, decode.

    Radar processing uses the monostatic self-echo waveform; communication
    CSI / equalization uses the one-way TDL-D waveform.  Both share P_tx.
    """
    cfg = config if config is not None else modulator.cfg
    tx = modulator.modulate(rng)
    r_comm, r_radar, noise_var, realiz = channel.apply(
        tx.time_signal,
        snr_db,
        rng,
        p_tx_w=p_tx_w,
        extra_loss_db=extra_loss_db,
        azimuth_true_rad=azimuth_true_rad,
        azimuth_steer_rad=azimuth_steer_rad,
    )
    y_radar, _ = demodulator.demodulate_pair(r_radar)
    y_comm, y_tf = demodulator.demodulate_pair(r_comm)

    radar = estimate_radar_parameters(
        y_radar,
        tx.pilot_loc,
        config=cfg,
        pilot_value=tx.pilot_value,
    )
    radar = _maybe_correct_radar(radar, cfg, realiz.radar_snr_db)
    h_est = estimate_dd_channel(
        y_comm,
        tx.pilot_loc,
        tx.pilot_value,
        cfg.csi_delay_span,
        cfg.csi_doppler_span,
    )
    fd_rms = estimate_doppler_spread(h_est, cfg)
    ridge = _select_ridge(cfg, fd_rms, snr_db)

    bits_hat, _x_hat = equalize_and_demodulate(
        y_comm,
        h_est,
        tx.data_mask,
        noise_var,
        config=cfg,
        signal_var=1.0,
        rx_tf_grid=y_tf,
        pilot_loc=tx.pilot_loc,
        pilot_value=tx.pilot_value,
        ridge=ridge,
    )
    if cfg.use_hamming_fec:
        bits_hat = decode_hamming74(bits_hat, int(tx.bits.size))
    n_bits = int(tx.bits.size)
    n_err = int(np.count_nonzero(bits_hat != tx.bits))
    true_r, true_v = cfg.target_range_m, cfg.target_velocity_mps
    record = TrialRecord(
        ber=n_err / max(n_bits, 1),
        n_bit_errors=n_err,
        n_bits=n_bits,
        range_error_m=radar.range_m - true_r,
        velocity_error_mps=radar.velocity_mps - true_v,
        radar=radar,
        comm_snr_db=realiz.comm_snr_db,
        radar_snr_db=realiz.radar_snr_db,
        blocked=realiz.blocked,
        doppler_spread_hz=fd_rms,
        ridge_used=ridge,
    )
    return record, tx, y_radar


def run_predictive_trial(
    modulator: OTFSModulator,
    demodulator: OTFSDemodulator,
    channel: HighMobilityChannel,
    snr_db: float,
    rng: np.random.Generator,
    prediction: PredictionResult,
    config: SimConfig | None = None,
    p_tx_w: float | None = None,
    precomp_mode: Literal["shared", "split", "none"] = "split",
    extra_loss_db: float = 0.0,
    azimuth_true_rad: float | None = None,
    azimuth_steer_rad: float | None = None,
) -> tuple[PredictiveTrialRecord, TransmitFrame, ComplexArray]:
    """One PHY cycle with GPS-based Doppler pre-compensation enabled.

    Parameters
    ----------
    precomp_mode:
        ``"split"`` (default, recommended) pre-rotates the comm and radar
        branches by their own true-Doppler multiple (``f̂_D`` and ``2 f̂_D``
        respectively) via :meth:`HighMobilityChannel.apply_with_split_precomp`,
        which nulls both residuals directly when the forecast is accurate.
        The estimator then adds ``2 f̂_D`` back before converting to velocity.
        ``"shared"`` reproduces the original single-ramp architecture
        (:meth:`HighMobilityChannel.apply_with_precomp`) and analytically
        corrects the resulting radar-side mismatch (report Eq. 19) by
        passing ``doppler_offset_hz = f̂_D`` into
        :func:`estimate_radar_parameters`.
        ``"none"`` skips the Doppler ramp (beam/power still follow kwargs).
    """
    cfg = config if config is not None else modulator.cfg
    tx = modulator.modulate(rng)

    if precomp_mode in {"none", "off"}:
        r_comm, r_radar, noise_var, realiz = channel.apply_with_unified_precomp(
            tx.time_signal,
            snr_db,
            rng,
            prediction,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
            precomp_mode="none",
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            p_tx_policy="oracle" if p_tx_w is None else "predicted",
        )
        radar_doppler_offset_hz = 0.0
    elif precomp_mode == "split":
        r_comm, r_radar, noise_var, realiz = channel.apply_with_split_precomp(
            tx.time_signal,
            snr_db,
            rng,
            predicted_comm_doppler_hz=prediction.predicted_comm_doppler_hz,
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
        )
        # Split mode pre-rotates the radar branch by its own ramp
        # (2*f_hat) before fading, so the residual the estimator sees is
        # (2 f_D - 2 f_hat).  Add that known ramp back before converting
        # to velocity, or a perfect forecast zeros the radar reading.
        radar_doppler_offset_hz = 2.0 * float(prediction.predicted_comm_doppler_hz)
    elif precomp_mode == "shared":
        r_comm, r_radar, noise_var, realiz = channel.apply_with_precomp(
            tx.time_signal,
            snr_db,
            rng,
            predicted_comm_doppler_hz=prediction.predicted_comm_doppler_hz,
            p_tx_w=p_tx_w,
            extra_loss_db=extra_loss_db,
            azimuth_true_rad=azimuth_true_rad,
            azimuth_steer_rad=azimuth_steer_rad,
        )
        radar_doppler_offset_hz = float(prediction.predicted_comm_doppler_hz)
    else:
        raise ValueError(f"Unknown precomp_mode: {precomp_mode!r}")

    y_radar, _ = demodulator.demodulate_pair(r_radar)
    y_comm, y_tf = demodulator.demodulate_pair(r_comm)

    radar = estimate_radar_parameters(
        y_radar,
        tx.pilot_loc,
        config=cfg,
        pilot_value=tx.pilot_value,
        doppler_offset_hz=radar_doppler_offset_hz,
    )
    radar = _maybe_correct_radar(radar, cfg, realiz.radar_snr_db)
    h_est = estimate_dd_channel(
        y_comm,
        tx.pilot_loc,
        tx.pilot_value,
        cfg.csi_delay_span,
        cfg.csi_doppler_span,
    )
    fd_rms = estimate_doppler_spread(h_est, cfg)
    ridge = _select_ridge(cfg, fd_rms, snr_db)

    bits_hat, _x_hat = equalize_and_demodulate(
        y_comm,
        h_est,
        tx.data_mask,
        noise_var,
        config=cfg,
        signal_var=1.0,
        rx_tf_grid=y_tf,
        pilot_loc=tx.pilot_loc,
        pilot_value=tx.pilot_value,
        ridge=ridge,
    )
    if cfg.use_hamming_fec:
        bits_hat = decode_hamming74(bits_hat, int(tx.bits.size))
    n_bits = int(tx.bits.size)
    n_err = int(np.count_nonzero(bits_hat != tx.bits))
    true_r, true_v = cfg.target_range_m, cfg.target_velocity_mps
    true_comm_doppler_hz = cfg.one_way_doppler_hz
    residual_comm_doppler_hz = true_comm_doppler_hz - prediction.predicted_comm_doppler_hz
    record = PredictiveTrialRecord(
        ber=n_err / max(n_bits, 1),
        n_bit_errors=n_err,
        n_bits=n_bits,
        range_error_m=radar.range_m - true_r,
        velocity_error_mps=radar.velocity_mps - true_v,
        radar=radar,
        comm_snr_db=realiz.comm_snr_db,
        radar_snr_db=realiz.radar_snr_db,
        blocked=realiz.blocked,
        doppler_spread_hz=fd_rms,
        ridge_used=ridge,
        predicted_comm_doppler_hz=prediction.predicted_comm_doppler_hz,
        true_comm_doppler_hz=true_comm_doppler_hz,
        residual_comm_doppler_hz=residual_comm_doppler_hz,
        predicted_velocity_mps=prediction.predicted_velocity_mps,
        true_velocity_mps=true_v,
        prediction_error_mps=prediction.predicted_velocity_mps - true_v,
    )
    return record, tx, y_radar


def _format_progress(
    snr_db: float,
    trial: int,
    n_trials: int,
    bit_errors: int,
    n_bits: int,
    se_range: float,
    se_vel: float,
    n_done: int,
    comm_snr_db: float = 0.0,
    radar_snr_db: float = 0.0,
) -> str:
    ber = bit_errors / max(n_bits, 1)
    rmse_r = np.sqrt(se_range / max(n_done, 1))
    rmse_v = np.sqrt(se_vel / max(n_done, 1))
    return (
        f"  SNR = {snr_db:+6.1f} dB | iter {trial:3d}/{n_trials:3d} | "
        f"BER = {ber:.3e} | range RMSE = {rmse_r:7.3f} m | "
        f"vel RMSE = {rmse_v:6.3f} m/s | "
        f"comm SNR = {comm_snr_db:+5.1f} dB | radar SNR = {radar_snr_db:+5.1f} dB"
    )


def run_monte_carlo(
    config: SimConfig,
    *,
    verbose: bool = True,
    collect_snapshot: bool = True,
) -> SimulationResults:
    """Sweep SNR and accumulate BER / radar RMSE with robust statistics."""
    snr_values = config.snr_db_values
    n_snr = int(snr_values.size)
    n_trials = int(config.n_monte_carlo)

    ber = np.zeros(n_snr, dtype=np.float64)
    range_rmse = np.zeros(n_snr, dtype=np.float64)
    vel_rmse = np.zeros(n_snr, dtype=np.float64)
    range_mae = np.zeros(n_snr, dtype=np.float64)
    vel_mae = np.zeros(n_snr, dtype=np.float64)
    range_iqr = np.zeros(n_snr, dtype=np.float64)
    vel_iqr = np.zeros(n_snr, dtype=np.float64)
    ber_lo = np.zeros(n_snr, dtype=np.float64)
    ber_hi = np.zeros(n_snr, dtype=np.float64)
    n_bits_per_snr = np.zeros(n_snr, dtype=np.int_)
    frac_blocked = np.zeros(n_snr, dtype=np.float64)
    crlb_r = np.zeros(n_snr, dtype=np.float64)
    crlb_v = np.zeros(n_snr, dtype=np.float64)
    radar_snr_nom = np.zeros(n_snr, dtype=np.float64)

    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    channel = HighMobilityChannel(config)
    rng = np.random.default_rng(config.rng_seed)

    snapshot_dd: ComplexArray | None = None
    snapshot_tx: TransmitFrame | None = None
    heatmap_snr = float(config.heatmap_snr_db)
    log_every = 1 if n_trials <= 40 else max(1, n_trials // 30)

    if verbose:
        print(config.summary())
        print(
            f"\nData payload per frame: {modulator.n_data_symbols} 16-QAM symbols "
            f"({modulator.n_data_bits} bits), "
            f"pilot+guard occupancy "
            f"{config.M * config.N - modulator.n_data_symbols}/{config.M * config.N} bins"
        )
        print(
            f"\nStarting Monte Carlo: {n_trials} frames x {n_snr} SNR points "
            f"= {n_trials * n_snr} OTFS frames\n"
        )

    t0 = time.perf_counter()
    for i_snr, snr_db in enumerate(snr_values):
        bit_errors = 0
        n_bits = 0
        n_blocked = 0
        range_errors = np.zeros(n_trials, dtype=np.float64)
        vel_errors = np.zeros(n_trials, dtype=np.float64)
        se_range = 0.0
        se_vel = 0.0
        for t in range(1, n_trials + 1):
            rec, tx, y_dd = run_single_trial(
                modulator, demodulator, channel, float(snr_db), rng
            )
            bit_errors += rec.n_bit_errors
            n_bits += rec.n_bits
            range_errors[t - 1] = rec.range_error_m
            vel_errors[t - 1] = rec.velocity_error_mps
            se_range += rec.range_error_m ** 2
            se_vel += rec.velocity_error_mps ** 2
            n_blocked += int(rec.blocked)

            if (
                collect_snapshot
                and snapshot_dd is None
                and abs(float(snr_db) - heatmap_snr) < 0.5 * config.snr_db_step
                and t == 1
            ):
                snapshot_dd = y_dd
                snapshot_tx = tx

            if verbose and (t % log_every == 0 or t == n_trials):
                print(
                    _format_progress(
                        float(snr_db),
                        t,
                        n_trials,
                        bit_errors,
                        n_bits,
                        se_range,
                        se_vel,
                        t,
                        rec.comm_snr_db,
                        rec.radar_snr_db,
                    ),
                    flush=True,
                )

        ber[i_snr] = bit_errors / max(n_bits, 1)
        range_rmse[i_snr], range_mae[i_snr], range_iqr[i_snr] = _error_stats(range_errors)
        vel_rmse[i_snr], vel_mae[i_snr], vel_iqr[i_snr] = _error_stats(vel_errors)
        ber_lo[i_snr], ber_hi[i_snr] = wilson_interval(bit_errors, n_bits)
        n_bits_per_snr[i_snr] = n_bits
        frac_blocked[i_snr] = n_blocked / max(n_trials, 1)
        radar_snr_nom[i_snr] = config.radar_snr_db_for_comm_snr(float(snr_db))
        radar_lin = 10.0 ** (radar_snr_nom[i_snr] / 10.0)
        crlb_r[i_snr], crlb_v[i_snr] = crlb_range_velocity(config, radar_lin)
        if verbose:
            print(
                f"  --> SNR {snr_db:+.0f} dB complete: "
                f"BER = {ber[i_snr]:.4e} "
                f"[{ber_lo[i_snr]:.3e}, {ber_hi[i_snr]:.3e}], "
                f"R_RMSE = {range_rmse[i_snr]:.4f} m (MAE {range_mae[i_snr]:.4f}), "
                f"v_RMSE = {vel_rmse[i_snr]:.4f} m/s, "
                f"blocked = {100.0 * frac_blocked[i_snr]:.1f}%\n",
                flush=True,
            )

    elapsed = time.perf_counter() - t0
    if verbose:
        print(f"Monte Carlo finished in {elapsed:.1f} s.")

    return SimulationResults(
        snr_db=snr_values,
        ber=ber,
        range_rmse_m=range_rmse,
        velocity_rmse_mps=vel_rmse,
        n_bits_per_snr=n_bits_per_snr,
        n_trials=n_trials,
        snapshot_dd=snapshot_dd,
        snapshot_tx=snapshot_tx,
        elapsed_s=elapsed,
        extra={
            "radar_snr_db": radar_snr_nom,
            "crlb_range_m": crlb_r,
            "crlb_velocity_mps": crlb_v,
        },
        range_mae_m=range_mae,
        velocity_mae_mps=vel_mae,
        range_iqr_m=range_iqr,
        velocity_iqr_mps=vel_iqr,
        ber_ci_low=ber_lo,
        ber_ci_high=ber_hi,
        fraction_blocked=frac_blocked,
    )


def run_ofdm_monte_carlo(
    config: SimConfig,
    *,
    verbose: bool = True,
) -> SimulationResults:
    """OFDM BER sweep over the *communication* link (same TDL-D / P_tx / noise)."""
    snr_values = config.snr_db_values
    n_snr = int(snr_values.size)
    n_trials = int(config.n_monte_carlo)

    ber = np.zeros(n_snr, dtype=np.float64)
    n_bits_per_snr = np.zeros(n_snr, dtype=np.int_)
    ber_lo = np.zeros(n_snr, dtype=np.float64)
    ber_hi = np.zeros(n_snr, dtype=np.float64)

    modulator = OFDMModulator(config)
    demodulator = OFDMDemodulator(config)
    channel = HighMobilityChannel(config)
    rng = np.random.default_rng(config.rng_seed)
    log_every = 1 if n_trials <= 40 else max(1, n_trials // 30)

    if verbose:
        print(
            f"\nStarting OFDM baseline: {n_trials} frames x {n_snr} SNR points, "
            f"{modulator.n_data_symbols} data / "
            f"{int(np.count_nonzero(modulator.pilot_mask))} comb-pilot bins\n"
        )

    t0 = time.perf_counter()
    for i_snr, snr_db in enumerate(snr_values):
        bit_errors = 0
        n_bits = 0
        for t in range(1, n_trials + 1):
            tx = modulator.modulate(rng)
            r_comm, _r_radar, noise_var, realiz = channel.apply(
                tx.time_signal, float(snr_db), rng
            )
            y_tf = demodulator.demodulate(r_comm)
            bits_hat = equalize_ofdm(y_tf, tx, noise_var)
            n_err = int(np.count_nonzero(bits_hat != tx.bits))
            bit_errors += n_err
            n_bits += int(tx.bits.size)
            if verbose and (t % log_every == 0 or t == n_trials):
                print(
                    f"  OFDM SNR = {float(snr_db):+6.1f} dB | iter {t:3d}/{n_trials:3d} | "
                    f"BER = {bit_errors / max(n_bits, 1):.3e} | "
                    f"comm SNR = {realiz.comm_snr_db:+5.1f} dB",
                    flush=True,
                )
        ber[i_snr] = bit_errors / max(n_bits, 1)
        n_bits_per_snr[i_snr] = n_bits
        ber_lo[i_snr], ber_hi[i_snr] = wilson_interval(bit_errors, n_bits)
        if verbose:
            print(
                f"  --> OFDM SNR {snr_db:+.0f} dB complete: BER = {ber[i_snr]:.4e}\n",
                flush=True,
            )

    elapsed = time.perf_counter() - t0
    if verbose:
        print(f"OFDM Monte Carlo finished in {elapsed:.1f} s.")
    zeros = np.zeros(n_snr, dtype=np.float64)
    return SimulationResults(
        snr_db=snr_values,
        ber=ber,
        range_rmse_m=zeros,
        velocity_rmse_mps=zeros,
        n_bits_per_snr=n_bits_per_snr,
        n_trials=n_trials,
        elapsed_s=elapsed,
        ber_ci_low=ber_lo,
        ber_ci_high=ber_hi,
        range_mae_m=zeros,
        velocity_mae_mps=zeros,
        range_iqr_m=zeros,
        velocity_iqr_mps=zeros,
        fraction_blocked=zeros,
    )


def run_empirical_validation(
    config: SimConfig,
    mat_path: str,
    snr_db: float = 20.0,
    max_frames: int = 500,
    *,
    power_mode: Literal["fixed_snr", "fixed_ptx"] = "fixed_snr",
    meas_std_range_m: float = 5.0,
    meas_std_vel_mps: float = 5.0,
) -> EmpiricalResult:
    """Replay OTFS-ISAC against real-world DeepSense highway trajectories."""
    print("\nStarting Phase 2: Empirical DeepSense Validation...")
    print(f"  power_mode = {power_mode}")

    kin = get_deepsense_kinematics(mat_path)
    n_frames = min(len(kin.ranges_m), max_frames)
    ranges = np.asarray(kin.ranges_m[:n_frames], dtype=np.float64)
    velocities = np.asarray(kin.velocities_mps[:n_frames], dtype=np.float64)
    timestamps = np.asarray(kin.timestamps_s[:n_frames], dtype=np.float64)
    pwr = None if kin.rx_power_lin is None else np.asarray(kin.rx_power_lin[:n_frames], dtype=np.float64)
    az = None if kin.azimuth_rad is None else np.asarray(kin.azimuth_rad[:n_frames], dtype=np.float64)

    extra_loss = np.zeros(n_frames, dtype=np.float64)
    if config.use_measured_beam_power and pwr is not None and np.any(pwr > 0.0):
        med = float(np.median(pwr[pwr > 0.0]))
        extra_loss = -10.0 * np.log10(np.maximum(pwr, 1e-18) / max(med, 1e-18))
        extra_loss = np.clip(extra_loss, -20.0, 40.0)
        print(
            f"  Measured beam power: median {med:.4g} (linear), "
            f"extra-loss span {extra_loss.min():+.1f}..{extra_loss.max():+.1f} dB"
        )

    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = 1e-3

    estimated_ranges = np.zeros(n_frames)
    estimated_velocities = np.zeros(n_frames)
    comm_snr = np.zeros(n_frames)
    radar_snr = np.zeros(n_frames)

    probe = replace(config, target_range_m=float(np.max(ranges)))
    cfg_base = replace(config, cp_len_override=probe.cp_len)

    p_tx_w: float | None = None
    if power_mode == "fixed_ptx":
        median_r = float(np.median(ranges))
        cfg_med = replace(cfg_base, target_range_m=median_r)
        p_tx_w = cfg_med.tx_power_w_for_comm_snr(snr_db)
        print(
            f"  Fixed P_tx = {p_tx_w:.3e} W "
            f"(20 dB mean comm SNR at median range {median_r:.1f} m)"
        )

    modulator = OTFSModulator(cfg_base)
    demodulator = OTFSDemodulator(cfg_base)
    rng = np.random.default_rng(config.rng_seed)

    t0 = time.perf_counter()
    for f in range(n_frames):
        cfg_f = replace(
            cfg_base,
            target_range_m=float(ranges[f]),
            target_velocity_kmh=float(velocities[f] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)
        rec, _tx, _y = run_single_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            config=cfg_f,
            p_tx_w=p_tx_w,
            extra_loss_db=float(extra_loss[f]),
            azimuth_true_rad=None if az is None else float(az[f]),
            azimuth_steer_rad=None if az is None else float(az[max(f - 1, 0)]),
        )
        estimated_ranges[f] = rec.radar.range_m
        estimated_velocities[f] = rec.radar.velocity_mps
        comm_snr[f] = rec.comm_snr_db
        radar_snr[f] = rec.radar_snr_db
        if f % 50 == 0:
            print(
                f"  Frame {f}/{n_frames} | True: {ranges[f]:.1f}m | "
                f"Est: {rec.radar.range_m:.1f}m | "
                f"comm SNR={rec.comm_snr_db:+5.1f} dB | "
                f"radar SNR={rec.radar_snr_db:+5.1f} dB"
            )

    tracker = ConstantVelocityKalmanFilter(
        meas_std_range_m=meas_std_range_m,
        meas_std_vel_mps=meas_std_vel_mps,
        init_range_m=float(estimated_ranges[0]) if n_frames else None,
        init_vel_mps=float(estimated_velocities[0]) if n_frames else None,
    )
    tracked_r, tracked_v = tracker.filter_sequence(
        estimated_ranges, estimated_velocities, dt
    )

    raw_r_rmse = float(np.sqrt(np.mean((estimated_ranges - ranges) ** 2)))
    trk_r_rmse = float(np.sqrt(np.mean((tracked_r - ranges) ** 2)))
    raw_v_rmse = float(np.sqrt(np.mean((estimated_velocities - velocities) ** 2)))
    trk_v_rmse = float(np.sqrt(np.mean((tracked_v - velocities) ** 2)))
    elapsed = time.perf_counter() - t0
    print(f"Empirical validation finished in {elapsed:.1f} s.")
    print(
        f"  Range RMSE vs GPS : raw {raw_r_rmse:.3f} m | Kalman {trk_r_rmse:.3f} m"
    )
    print(
        f"  Velocity RMSE vs GPS : raw {raw_v_rmse:.3f} m/s | Kalman {trk_v_rmse:.3f} m/s"
    )

    return EmpiricalResult(
        true_ranges_m=ranges,
        estimated_ranges_m=estimated_ranges,
        tracked_ranges_m=tracked_r,
        true_velocities_mps=velocities,
        estimated_velocities_mps=estimated_velocities,
        tracked_velocities_mps=tracked_v,
        timestamps_s=timestamps,
        comm_snr_db=comm_snr,
        radar_snr_db=radar_snr,
        dt_s=dt,
    )
