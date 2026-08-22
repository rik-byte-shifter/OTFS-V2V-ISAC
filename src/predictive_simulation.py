"""GPS-predictive DFRC experiments built on top of the existing OTFS simulator."""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from src.array_factor import ula_power_gain
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.gps_aggregator import GPSAggregator, build_default_scenario_map, ensure_extracted_gps_dir
from src.gps_predictor import GPSVelocityPredictor, LinearExtrapolationPredictor
from src.otfs_modem import OTFSDemodulator, OTFSModulator
from src.regime_predictor import IMMVelocityPredictor, to_gated_prediction
from src.simulation import run_predictive_trial, run_single_trial

PredictorType = Literal["kalman", "imm", "ml", "linear", "hybrid"]
ControlMode = Literal[
    "reactive_nobeam",
    "reactive_beam_power",
    "pred_doppler",
    "pred_beam_power",
    "unified",
]
CONTROL_MODES: tuple[ControlMode, ...] = (
    "reactive_nobeam",
    "reactive_beam_power",
    "pred_doppler",
    "pred_beam_power",
    "unified",
)


@dataclass
class PredictiveScenarioResult:
    """Per-frame baseline vs proposed metrics over one GPS trajectory."""

    scenario_name: str
    timestamps_s: NDArray[np.float64]
    true_ranges_m: NDArray[np.float64]
    true_velocities_mps: NDArray[np.float64]
    predicted_velocities_mps: NDArray[np.float64]
    predicted_comm_doppler_hz: NDArray[np.float64]
    residual_comm_doppler_hz: NDArray[np.float64]
    baseline_range_rmse_m: float
    proposed_range_rmse_m: float
    baseline_velocity_rmse_mps: float
    proposed_velocity_rmse_mps: float
    prediction_rmse_mps: float
    baseline_comm_snr_db: NDArray[np.float64]
    proposed_comm_snr_db: NDArray[np.float64]
    baseline_radar_snr_db: NDArray[np.float64]
    proposed_radar_snr_db: NDArray[np.float64]
    baseline_range_error_m: NDArray[np.float64]
    proposed_range_error_m: NDArray[np.float64]
    baseline_velocity_error_mps: NDArray[np.float64]
    proposed_velocity_error_mps: NDArray[np.float64]
    blend_weight: NDArray[np.float64] | None = None


@dataclass
class PredictiveSweepResult:
    """BER comparison between baseline and predictive DFRC across SNR."""

    snr_db: NDArray[np.float64]
    baseline_ber: NDArray[np.float64]
    proposed_ber: NDArray[np.float64]
    prediction_rmse_mps: NDArray[np.float64]
    residual_comm_doppler_hz: NDArray[np.float64]


def load_or_build_trajectory(workspace_root: str | Path, scenario_name: str) -> pd.DataFrame:
    """Load an aggregated HDF5 trajectory, or build it from raw GPS text logs."""
    root = Path(workspace_root)
    out_path = root / "data" / f"{scenario_name}_trajectory.h5"
    if out_path.exists():
        return pd.read_hdf(out_path, key="trajectory")
    paths = build_default_scenario_map(root)
    if scenario_name not in paths:
        raise FileNotFoundError(f"Unknown scenario {scenario_name}")
    gps_dir = ensure_extracted_gps_dir(paths[scenario_name], workspace_root=root)
    aggregator = GPSAggregator(root)
    aggregation = aggregator.aggregate_scenario(gps_dir, scenario_name=scenario_name)
    aggregator.save_hdf5(aggregation, out_path)
    return aggregation.frame


def _azimuth_series(frame: pd.DataFrame) -> NDArray[np.float64]:
    if "azimuth_rad" not in frame.columns:
        return np.zeros(len(frame), dtype=np.float64)
    return np.asarray(frame["azimuth_rad"].to_numpy(dtype=np.float64))


def _azimuth_kwargs(frame: pd.DataFrame, i: int) -> dict[str, float]:
    az = _azimuth_series(frame)
    true = float(az[i])
    steer = float(az[max(i - 1, 0)])
    return {"azimuth_true_rad": true, "azimuth_steer_rad": steer}


def _predictor_from_config(config: SimConfig) -> GPSVelocityPredictor:
    return GPSVelocityPredictor(
        carrier_hz=config.carrier_freq_hz,
        process_accel_std_mps2=2.5,
        meas_std_range_m=max(config.range_resolution_m, 1.0),
        meas_std_vel_mps=max(config.velocity_resolution_mps, 0.5),
    )


def _make_predictor(
    config: SimConfig,
    predictor_type: PredictorType,
    *,
    ml_model_path: str | Path | None = None,
):
    if predictor_type == "kalman":
        return _predictor_from_config(config)
    if predictor_type == "imm":
        return IMMVelocityPredictor(carrier_hz=config.carrier_freq_hz)
    if predictor_type == "linear":
        return LinearExtrapolationPredictor(carrier_hz=config.carrier_freq_hz)
    if predictor_type == "ml":
        from src.ml_predictor import MLKinematicPredictor

        path = Path(ml_model_path or config.ml_model_path)
        if not path.is_file():
            alt = Path(__file__).resolve().parent.parent / path
            if alt.is_file():
                path = alt
        return MLKinematicPredictor.from_path(
            config.carrier_freq_hz,
            path,
            history_len=config.history_window_samples,
        )
    if predictor_type == "hybrid":
        from src.hybrid_predictor import HybridKinematicPredictor

        path = Path(ml_model_path or "models/gps_gru_hybrid.pth")
        if not path.is_file():
            alt = Path(__file__).resolve().parent.parent / path
            if alt.is_file():
                path = alt
        return HybridKinematicPredictor.from_path(
            config.carrier_freq_hz,
            path,
            history_len=config.history_window_samples,
        )
    raise ValueError(f"Unknown predictor_type: {predictor_type!r}")


def _ingest_predictor(predictor, timestamp_s: float, range_m: float, velocity_mps: float, azimuth_rad: float) -> None:
    predictor.ingest(timestamp_s, range_m, velocity_mps, azimuth_rad=float(azimuth_rad))


def _pack_forecast(predictor, horizon_s: float, config: SimConfig):
    raw = predictor.predict_horizon(horizon_s)
    if hasattr(raw, "predicted_comm_doppler_std_hz"):
        return to_gated_prediction(raw, doppler_resolution_hz=config.doppler_resolution_hz), raw
    return raw, raw


def _control_policy(
    mode: ControlMode,
    i: int,
    ranges: NDArray[np.float64],
    azimuths: NDArray[np.float64],
    forecast,
    cfg: SimConfig,
    snr_db: float,
) -> tuple[float, float, bool]:
    """Return (steer_rad, p_tx_w, use_doppler_precomp)."""
    lag = max(i - 1, 0)
    r_lag = float(ranges[lag])
    az_lag = float(azimuths[lag])
    r_hat = float(getattr(forecast, "predicted_range_m", r_lag))
    az_hat = float(getattr(forecast, "predicted_azimuth_rad", az_lag))
    if mode == "reactive_nobeam":
        return 0.0, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_lag), False
    if mode == "reactive_beam_power":
        return az_lag, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_lag), False
    if mode == "pred_doppler":
        return az_lag, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_lag), True
    if mode == "pred_beam_power":
        return az_hat, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_hat), False
    if mode == "unified":
        return az_hat, cfg.tx_power_w_for_comm_snr(snr_db, range_m=r_hat), True
    raise ValueError(f"Unknown control_mode: {mode!r}")


def run_predictive_replay(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    snr_db: float = 20.0,
    max_frames: int = 300,
    precomp_mode: str = "split",
) -> PredictiveScenarioResult:
    """Replay one scenario and compare baseline vs predictive pre-compensation.

    ``precomp_mode`` is forwarded to :func:`src.simulation.run_predictive_trial`
    (``"split"`` -- branch-matched ramps, recommended default after the Eq. 19
    correction; ``"shared"`` -- original single-ramp architecture with the
    analytic radar-side offset correction).
    """
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)

    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)

    warmup = min(3, n_frames)
    n_eval = n_frames - warmup
    if n_eval <= 0:
        raise ValueError("Trajectory shorter than the causal warmup.")

    baseline_range_error = np.zeros(n_eval, dtype=np.float64)
    proposed_range_error = np.zeros(n_eval, dtype=np.float64)
    baseline_vel_error = np.zeros(n_eval, dtype=np.float64)
    proposed_vel_error = np.zeros(n_eval, dtype=np.float64)
    baseline_comm_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_comm_snr = np.zeros(n_eval, dtype=np.float64)
    baseline_radar_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_radar_snr = np.zeros(n_eval, dtype=np.float64)
    pred_vel = np.zeros(n_eval, dtype=np.float64)
    pred_fd = np.zeros(n_eval, dtype=np.float64)
    residual_fd = np.zeros(n_eval, dtype=np.float64)

    predictor = _predictor_from_config(config)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    rng = np.random.default_rng(config.rng_seed)

    for i in range(warmup):
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

    eval_ts = timestamps[warmup:]
    eval_r = true_ranges[warmup:]
    eval_v = true_vel[warmup:]

    for j, i in enumerate(range(warmup, n_frames)):
        cfg_f = replace(
            config,
            target_range_m=float(true_ranges[i]),
            target_velocity_kmh=float(true_vel[i] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)

        az = _azimuth_kwargs(frame, i)
        base_rec, _tx_b, _y_b = run_single_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            config=cfg_f,
            **az,
        )
        baseline_range_error[j] = base_rec.range_error_m
        baseline_vel_error[j] = base_rec.velocity_error_mps
        baseline_comm_snr[j] = base_rec.comm_snr_db
        baseline_radar_snr[j] = base_rec.radar_snr_db

        horizon_s = max(dt[i], config.prediction_horizon_s)
        prediction = predictor.predict_horizon(horizon_s)
        prop_rec, _tx_p, _y_p = run_predictive_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            prediction,
            config=cfg_f,
            precomp_mode=precomp_mode,
            **az,
        )
        proposed_range_error[j] = prop_rec.range_error_m
        proposed_vel_error[j] = prop_rec.velocity_error_mps
        proposed_comm_snr[j] = prop_rec.comm_snr_db
        proposed_radar_snr[j] = prop_rec.radar_snr_db
        pred_vel[j] = prediction.predicted_velocity_mps
        pred_fd[j] = prediction.predicted_comm_doppler_hz
        residual_fd[j] = prop_rec.residual_comm_doppler_hz

        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

    return PredictiveScenarioResult(
        scenario_name=str(frame.attrs.get("scenario_name", "trajectory")),
        timestamps_s=eval_ts,
        true_ranges_m=eval_r,
        true_velocities_mps=eval_v,
        predicted_velocities_mps=pred_vel,
        predicted_comm_doppler_hz=pred_fd,
        residual_comm_doppler_hz=residual_fd,
        baseline_range_rmse_m=float(np.sqrt(np.mean(baseline_range_error ** 2))),
        proposed_range_rmse_m=float(np.sqrt(np.mean(proposed_range_error ** 2))),
        baseline_velocity_rmse_mps=float(np.sqrt(np.mean(baseline_vel_error ** 2))),
        proposed_velocity_rmse_mps=float(np.sqrt(np.mean(proposed_vel_error ** 2))),
        prediction_rmse_mps=float(np.sqrt(np.mean((pred_vel - eval_v) ** 2))),
        baseline_comm_snr_db=baseline_comm_snr,
        proposed_comm_snr_db=proposed_comm_snr,
        baseline_radar_snr_db=baseline_radar_snr,
        proposed_radar_snr_db=proposed_radar_snr,
        baseline_range_error_m=baseline_range_error,
        proposed_range_error_m=proposed_range_error,
        baseline_velocity_error_mps=baseline_vel_error,
        proposed_velocity_error_mps=proposed_vel_error,
    )


def run_predictive_replay_regime_aware(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    snr_db: float = 20.0,
    max_frames: int = 300,
    precomp_mode: str = "split",
) -> PredictiveScenarioResult:
    """Same as :func:`run_predictive_replay`, but the predictor is the
    regime-aware IMM (:class:`src.regime_predictor.IMMVelocityPredictor`)
    with uncertainty-gated blending, instead of the plain constant-velocity
    Kalman filter.

    Returns the same :class:`PredictiveScenarioResult` shape as
    :func:`run_predictive_replay` so downstream plotting code (Figs. 13-15)
    needs no changes.  Per-frame ``blend_weight`` is populated for the
    compensation-confidence diagnostic.
    """
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)

    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)

    warmup = min(3, n_frames)
    n_eval = n_frames - warmup
    if n_eval <= 0:
        raise ValueError("Trajectory shorter than the causal warmup.")

    baseline_range_error = np.zeros(n_eval, dtype=np.float64)
    proposed_range_error = np.zeros(n_eval, dtype=np.float64)
    baseline_vel_error = np.zeros(n_eval, dtype=np.float64)
    proposed_vel_error = np.zeros(n_eval, dtype=np.float64)
    baseline_comm_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_comm_snr = np.zeros(n_eval, dtype=np.float64)
    baseline_radar_snr = np.zeros(n_eval, dtype=np.float64)
    proposed_radar_snr = np.zeros(n_eval, dtype=np.float64)
    pred_vel = np.zeros(n_eval, dtype=np.float64)
    pred_fd = np.zeros(n_eval, dtype=np.float64)
    residual_fd = np.zeros(n_eval, dtype=np.float64)
    blend_weight = np.zeros(n_eval, dtype=np.float64)

    predictor = IMMVelocityPredictor(carrier_hz=config.carrier_freq_hz)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    rng = np.random.default_rng(config.rng_seed)

    for i in range(warmup):
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

    eval_ts = timestamps[warmup:]
    eval_r = true_ranges[warmup:]
    eval_v = true_vel[warmup:]

    for j, i in enumerate(range(warmup, n_frames)):
        cfg_f = replace(
            config,
            target_range_m=float(true_ranges[i]),
            target_velocity_kmh=float(true_vel[i] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)

        az = _azimuth_kwargs(frame, i)
        base_rec, _tx_b, _y_b = run_single_trial(
            modulator, demodulator, channel, snr_db, rng, config=cfg_f, **az
        )
        baseline_range_error[j] = base_rec.range_error_m
        baseline_vel_error[j] = base_rec.velocity_error_mps
        baseline_comm_snr[j] = base_rec.comm_snr_db
        baseline_radar_snr[j] = base_rec.radar_snr_db

        horizon_s = max(dt[i], config.prediction_horizon_s)
        imm_result = predictor.predict_horizon(horizon_s)
        gated = to_gated_prediction(
            imm_result, doppler_resolution_hz=cfg_f.doppler_resolution_hz
        )
        prop_rec, _tx_p, _y_p = run_predictive_trial(
            modulator,
            demodulator,
            channel,
            snr_db,
            rng,
            gated,
            config=cfg_f,
            precomp_mode=precomp_mode,
            **az,
        )
        proposed_range_error[j] = prop_rec.range_error_m
        proposed_vel_error[j] = prop_rec.velocity_error_mps
        proposed_comm_snr[j] = prop_rec.comm_snr_db
        proposed_radar_snr[j] = prop_rec.radar_snr_db
        pred_vel[j] = imm_result.predicted_velocity_mps
        pred_fd[j] = gated.predicted_comm_doppler_hz
        residual_fd[j] = prop_rec.residual_comm_doppler_hz
        blend_weight[j] = gated.blend_weight

        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

    return PredictiveScenarioResult(
        scenario_name=str(frame.attrs.get("scenario_name", "trajectory")) + "_regime_aware",
        timestamps_s=eval_ts,
        true_ranges_m=eval_r,
        true_velocities_mps=eval_v,
        predicted_velocities_mps=pred_vel,
        predicted_comm_doppler_hz=pred_fd,
        residual_comm_doppler_hz=residual_fd,
        baseline_range_rmse_m=float(np.sqrt(np.mean(baseline_range_error ** 2))),
        proposed_range_rmse_m=float(np.sqrt(np.mean(proposed_range_error ** 2))),
        baseline_velocity_rmse_mps=float(np.sqrt(np.mean(baseline_vel_error ** 2))),
        proposed_velocity_rmse_mps=float(np.sqrt(np.mean(proposed_vel_error ** 2))),
        prediction_rmse_mps=float(np.sqrt(np.mean((pred_vel - eval_v) ** 2))),
        baseline_comm_snr_db=baseline_comm_snr,
        proposed_comm_snr_db=proposed_comm_snr,
        baseline_radar_snr_db=baseline_radar_snr,
        proposed_radar_snr_db=proposed_radar_snr,
        baseline_range_error_m=baseline_range_error,
        proposed_range_error_m=proposed_range_error,
        baseline_velocity_error_mps=baseline_vel_error,
        proposed_velocity_error_mps=proposed_vel_error,
        blend_weight=blend_weight,
    )


def run_predictive_ber_sweep(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    max_frames: int = 120,
    precomp_mode: str = "split",
) -> PredictiveSweepResult:
    """Compare baseline and proposed BER using a trajectory-driven velocity prior.

    ``precomp_mode`` is forwarded to :func:`src.simulation.run_predictive_trial`.
    """
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)

    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)

    warmup = min(3, n_frames)
    n_eval = max(n_frames - warmup, 1)

    snr_values = config.snr_db_values
    baseline_ber = np.zeros_like(snr_values, dtype=np.float64)
    proposed_ber = np.zeros_like(snr_values, dtype=np.float64)
    prediction_rmse = np.zeros_like(snr_values, dtype=np.float64)
    residual_fd = np.zeros_like(snr_values, dtype=np.float64)

    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)

    for i_snr, snr_db in enumerate(snr_values):
        rng = np.random.default_rng(config.rng_seed + i_snr)
        predictor = _predictor_from_config(config)
        for i in range(warmup):
            _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

        n_err_base = 0
        n_err_prop = 0
        n_bits = 0
        pred_err_acc = 0.0
        resid_acc = 0.0

        for i in range(warmup, n_frames):
            cfg_f = replace(
                config,
                target_range_m=float(true_ranges[i]),
                target_velocity_kmh=float(true_vel[i] * 3.6),
            )
            channel = HighMobilityChannel(cfg_f)
            az = _azimuth_kwargs(frame, i)
            rec_base, _tx_b, _ = run_single_trial(
                modulator,
                demodulator,
                channel,
                float(snr_db),
                rng,
                config=cfg_f,
                **az,
            )
            prediction = predictor.predict_horizon(max(dt[i], config.prediction_horizon_s))
            rec_prop, _tx_p, _ = run_predictive_trial(
                modulator,
                demodulator,
                channel,
                float(snr_db),
                rng,
                prediction,
                config=cfg_f,
                precomp_mode=precomp_mode,
                **az,
            )
            n_err_base += rec_base.n_bit_errors
            n_err_prop += rec_prop.n_bit_errors
            n_bits += rec_base.n_bits
            pred_err_acc += (prediction.predicted_velocity_mps - true_vel[i]) ** 2
            resid_acc += rec_prop.residual_comm_doppler_hz ** 2
            _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

        baseline_ber[i_snr] = n_err_base / max(n_bits, 1)
        proposed_ber[i_snr] = n_err_prop / max(n_bits, 1)
        prediction_rmse[i_snr] = float(np.sqrt(pred_err_acc / n_eval))
        residual_fd[i_snr] = float(np.sqrt(resid_acc / n_eval))

    return PredictiveSweepResult(
        snr_db=snr_values,
        baseline_ber=baseline_ber,
        proposed_ber=proposed_ber,
        prediction_rmse_mps=prediction_rmse,
        residual_comm_doppler_hz=residual_fd,
    )


@dataclass
class ControlReplayResult:
    """One control-mode replay (Phase 4 ablation)."""

    control_mode: str
    predictor_type: str
    scenario_name: str
    timestamps_s: NDArray[np.float64]
    true_ranges_m: NDArray[np.float64]
    true_velocities_mps: NDArray[np.float64]
    true_azimuth_rad: NDArray[np.float64]
    predicted_ranges_m: NDArray[np.float64]
    predicted_velocities_mps: NDArray[np.float64]
    predicted_azimuth_rad: NDArray[np.float64]
    steer_azimuth_rad: NDArray[np.float64]
    lag1_azimuth_rad: NDArray[np.float64]
    ula_power_one_way: NDArray[np.float64]
    ula_power_lag1: NDArray[np.float64]
    comm_snr_db: NDArray[np.float64]
    radar_snr_db: NDArray[np.float64]
    range_error_m: NDArray[np.float64]
    velocity_error_mps: NDArray[np.float64]
    n_bit_errors: int
    n_bits: int
    ber: float
    range_rmse_m: float
    velocity_rmse_mps: float
    azimuth_rmse_deg: float
    mean_af_db: float
    frame_bit_errors: NDArray[np.int64] | None = None
    frame_n_bits: NDArray[np.int64] | None = None


def bootstrap_metric_ci(
    values: NDArray[np.float64],
    *,
    n_boot: int = 2000,
    seed: int = 2026,
    alpha: float = 0.05,
    reducer: str = "rmse",
) -> tuple[float, float, float]:
    """Bootstrap 95% CI for RMSE / mean of a 1-D error array.

    Returns ``(point, lo, hi)``.
    """
    x = np.asarray(values, dtype=np.float64).reshape(-1)
    if x.size == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)

    def _reduce(sample: NDArray[np.float64]) -> float:
        if reducer == "mean":
            return float(np.mean(sample))
        if reducer == "mean_db":
            return float(np.mean(10.0 * np.log10(np.maximum(sample, 1e-12))))
        return float(np.sqrt(np.mean(sample ** 2)))

    point = _reduce(x)
    boots = np.empty(int(n_boot), dtype=np.float64)
    n = x.size
    for i in range(int(n_boot)):
        sample = x[rng.integers(0, n, size=n)]
        boots[i] = _reduce(sample)
    lo = float(np.quantile(boots, alpha / 2.0))
    hi = float(np.quantile(boots, 1.0 - alpha / 2.0))
    return point, lo, hi


def bootstrap_control_cis(
    rec: ControlReplayResult,
    *,
    n_boot: int = 2000,
    seed: int = 2026,
) -> dict[str, tuple[float, float, float]]:
    """Bootstrap CIs for range RMSE, azimuth RMSE, mean AF, and frame BER."""
    az_err = np.arctan2(
        np.sin(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
        np.cos(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
    )
    out = {
        "range_rmse_m": bootstrap_metric_ci(rec.range_error_m, n_boot=n_boot, seed=seed, reducer="rmse"),
        "azimuth_rmse_deg": bootstrap_metric_ci(
            az_err * 180.0 / np.pi, n_boot=n_boot, seed=seed + 1, reducer="rmse"
        ),
        "mean_af_db": bootstrap_metric_ci(
            rec.ula_power_one_way, n_boot=n_boot, seed=seed + 2, reducer="mean_db"
        ),
    }
    if rec.frame_bit_errors is not None and rec.frame_n_bits is not None:
        fe = np.asarray(rec.frame_bit_errors, dtype=np.float64)
        fb = np.asarray(rec.frame_n_bits, dtype=np.float64)
        frame_ber = fe / np.maximum(fb, 1.0)
        out["ber"] = bootstrap_metric_ci(frame_ber, n_boot=n_boot, seed=seed + 3, reducer="mean")
    else:
        out["ber"] = (rec.ber, float("nan"), float("nan"))
    return out


@dataclass
class ControlSweepResult:
    """BER vs SNR for one control mode."""

    control_mode: str
    snr_db: NDArray[np.float64]
    ber: NDArray[np.float64]
    range_rmse_m: NDArray[np.float64]


def run_control_replay(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    control_mode: ControlMode,
    predictor_type: PredictorType = "ml",
    snr_db: float = 20.0,
    max_frames: int = 220,
    precomp_mode: str = "split",
    ml_model_path: str | Path | None = None,
) -> ControlReplayResult:
    """Causal replay of one TX-control policy. Channel geometry is always truth."""
    frame = trajectory.sort_values("timestamp_s").reset_index(drop=True)
    if frame.empty:
        raise ValueError("Trajectory is empty.")
    n_frames = min(int(max_frames), len(frame))
    frame = frame.iloc[:n_frames].reset_index(drop=True)

    timestamps = frame["timestamp_s"].to_numpy(dtype=np.float64)
    true_ranges = frame["distance_m"].to_numpy(dtype=np.float64)
    true_vel = frame["v_rel_mps"].to_numpy(dtype=np.float64)
    az_all = _azimuth_series(frame)
    dt = np.ones(n_frames, dtype=np.float64)
    if n_frames > 1:
        dt[1:] = np.diff(timestamps)
        dt[dt <= 0.0] = max(config.prediction_horizon_s, 1e-3)

    if predictor_type in ("ml", "hybrid"):
        warmup = min(max(int(config.history_window_samples), 3), n_frames - 1)
    else:
        warmup = min(3, n_frames - 1)
    n_eval = n_frames - warmup
    if n_eval <= 0:
        raise ValueError("Trajectory shorter than the causal warmup.")

    predictor = _make_predictor(config, predictor_type, ml_model_path=ml_model_path)
    modulator = OTFSModulator(config)
    demodulator = OTFSDemodulator(config)
    rng = np.random.default_rng(config.rng_seed)
    for i in range(warmup):
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

    pred_r = np.zeros(n_eval, dtype=np.float64)
    pred_v = np.zeros(n_eval, dtype=np.float64)
    pred_az = np.zeros(n_eval, dtype=np.float64)
    steer_az = np.zeros(n_eval, dtype=np.float64)
    lag1_az = np.zeros(n_eval, dtype=np.float64)
    af_used = np.zeros(n_eval, dtype=np.float64)
    af_lag1 = np.zeros(n_eval, dtype=np.float64)
    comm_snr = np.zeros(n_eval, dtype=np.float64)
    radar_snr = np.zeros(n_eval, dtype=np.float64)
    range_err = np.zeros(n_eval, dtype=np.float64)
    vel_err = np.zeros(n_eval, dtype=np.float64)
    frame_errs = np.zeros(n_eval, dtype=np.int64)
    frame_bits = np.zeros(n_eval, dtype=np.int64)
    n_err = 0
    n_bits = 0

    for j, i in enumerate(range(warmup, n_frames)):
        cfg_f = replace(
            config,
            target_range_m=float(true_ranges[i]),
            target_velocity_kmh=float(true_vel[i] * 3.6),
        )
        channel = HighMobilityChannel(cfg_f)
        horizon_s = max(dt[i], config.prediction_horizon_s)
        forecast, raw = _pack_forecast(predictor, horizon_s, cfg_f)
        steer, p_tx, use_doppler = _control_policy(
            control_mode, i, true_ranges, az_all, forecast, cfg_f, snr_db
        )
        az_true = float(az_all[i])
        if use_doppler:
            rec, _tx, _y = run_predictive_trial(
                modulator,
                demodulator,
                channel,
                snr_db,
                rng,
                forecast,
                config=cfg_f,
                p_tx_w=p_tx,
                precomp_mode=precomp_mode,
                azimuth_true_rad=az_true,
                azimuth_steer_rad=steer,
            )
        else:
            rec, _tx, _y = run_single_trial(
                modulator,
                demodulator,
                channel,
                snr_db,
                rng,
                config=cfg_f,
                p_tx_w=p_tx,
                azimuth_true_rad=az_true,
                azimuth_steer_rad=steer,
            )
        pred_r[j] = float(getattr(raw, "predicted_range_m", getattr(forecast, "predicted_range_m", 0.0)))
        pred_v[j] = float(getattr(raw, "predicted_velocity_mps", forecast.predicted_velocity_mps))
        pred_az[j] = float(getattr(forecast, "predicted_azimuth_rad", 0.0))
        steer_az[j] = steer
        lag1_az[j] = float(az_all[max(i - 1, 0)])
        af_used[j] = ula_power_gain(
            az_true, steer, n_elements=cfg_f.n_array_elements, d_over_lambda=cfg_f.element_spacing_lambda
        )
        af_lag1[j] = ula_power_gain(
            az_true,
            lag1_az[j],
            n_elements=cfg_f.n_array_elements,
            d_over_lambda=cfg_f.element_spacing_lambda,
        )
        comm_snr[j] = rec.comm_snr_db
        radar_snr[j] = rec.radar_snr_db
        range_err[j] = rec.range_error_m
        vel_err[j] = rec.velocity_error_mps
        frame_errs[j] = int(rec.n_bit_errors)
        frame_bits[j] = int(rec.n_bits)
        n_err += rec.n_bit_errors
        n_bits += rec.n_bits
        _ingest_predictor(predictor, timestamps[i], true_ranges[i], true_vel[i], az_all[i])

    az_err = np.arctan2(
        np.sin(pred_az - az_all[warmup:]),
        np.cos(pred_az - az_all[warmup:]),
    )
    af_db = 10.0 * np.log10(np.maximum(af_used, 1e-12))
    return ControlReplayResult(
        control_mode=control_mode,
        predictor_type=predictor_type,
        scenario_name=str(frame.attrs.get("scenario_name", "trajectory")),
        timestamps_s=timestamps[warmup:],
        true_ranges_m=true_ranges[warmup:],
        true_velocities_mps=true_vel[warmup:],
        true_azimuth_rad=az_all[warmup:],
        predicted_ranges_m=pred_r,
        predicted_velocities_mps=pred_v,
        predicted_azimuth_rad=pred_az,
        steer_azimuth_rad=steer_az,
        lag1_azimuth_rad=lag1_az,
        ula_power_one_way=af_used,
        ula_power_lag1=af_lag1,
        comm_snr_db=comm_snr,
        radar_snr_db=radar_snr,
        range_error_m=range_err,
        velocity_error_mps=vel_err,
        n_bit_errors=int(n_err),
        n_bits=int(n_bits),
        ber=float(n_err / max(n_bits, 1)),
        range_rmse_m=float(np.sqrt(np.mean(range_err ** 2))),
        velocity_rmse_mps=float(np.sqrt(np.mean(vel_err ** 2))),
        azimuth_rmse_deg=float(np.sqrt(np.mean(az_err ** 2)) * 180.0 / np.pi),
        mean_af_db=float(np.mean(af_db)),
        frame_bit_errors=frame_errs,
        frame_n_bits=frame_bits,
    )


def run_control_ber_sweep(
    config: SimConfig,
    trajectory: pd.DataFrame,
    *,
    control_mode: ControlMode,
    predictor_type: PredictorType = "ml",
    max_frames: int = 80,
    precomp_mode: str = "split",
    ml_model_path: str | Path | None = None,
) -> ControlSweepResult:
    """SNR sweep for one control mode on a GPS trajectory."""
    snr_values = config.snr_db_values
    ber = np.zeros_like(snr_values, dtype=np.float64)
    rmse = np.zeros_like(snr_values, dtype=np.float64)
    for i_snr, snr_db in enumerate(snr_values):
        rec = run_control_replay(
            config,
            trajectory,
            control_mode=control_mode,
            predictor_type=predictor_type,
            snr_db=float(snr_db),
            max_frames=max_frames,
            precomp_mode=precomp_mode,
            ml_model_path=ml_model_path,
        )
        ber[i_snr] = rec.ber
        rmse[i_snr] = rec.range_rmse_m
    return ControlSweepResult(control_mode=control_mode, snr_db=snr_values, ber=ber, range_rmse_m=rmse)
