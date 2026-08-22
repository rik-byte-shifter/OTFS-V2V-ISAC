"""Entry point: run the OTFS-ISAC Monte Carlo campaign and emit IEEE figures.

Usage
-----
    python main.py

Outputs are written to ``results/figures/`` as 300 dpi PDF and PNG files.
Set ``OTFS_MC_TRIALS`` (default 300) for a faster development sweep.
"""

from __future__ import annotations

import os
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib


def _configure_matplotlib_backend() -> None:
    """Pick an interactive backend locally, Agg on headless / CI runs."""
    if os.environ.get("MPLBACKEND"):
        return
    headless = os.environ.get("OTFS_HEADLESS", "").strip().lower() in {"1", "true", "yes"}
    linux_no_display = sys.platform not in {"win32", "darwin"} and not os.environ.get("DISPLAY")
    if headless or linux_no_display:
        matplotlib.use("Agg")
        return
    for name in ("TkAgg", "Qt5Agg"):
        try:
            matplotlib.use(name, force=False)
            return
        except Exception:
            continue
    matplotlib.use("Agg")


_configure_matplotlib_backend()
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import LogLocator, NullFormatter
from numpy.typing import NDArray
from matplotlib.patches import FancyBboxPatch

from src.config import CONFIG, SimConfig
from src.dataset_loader import find_deepsense_mat
from src.otfs_modem import OTFSModulator, otfs_roundtrip_mse
from src.predictive_simulation import (
    CONTROL_MODES,
    ControlReplayResult,
    ControlSweepResult,
    PredictiveScenarioResult,
    PredictiveSweepResult,
    load_or_build_trajectory,
    run_control_ber_sweep,
    run_control_replay,
    run_predictive_ber_sweep,
    run_predictive_replay,
    run_predictive_replay_regime_aware,
)
from src.simulation import (
    EmpiricalResult,
    SimulationResults,
    run_empirical_validation,
    run_monte_carlo,
    run_ofdm_monte_carlo,
)

ROOT = Path(__file__).resolve().parent
FIG_DIR = ROOT / "results" / "figures"


def _apply_ieee_style() -> None:
    """Matplotlib rcParams targeting IEEE Transactions / conference figures."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 10,
            "axes.labelsize": 11,
            "axes.titlesize": 11,
            "axes.linewidth": 0.8,
            "legend.fontsize": 8.5,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.major.size": 3.5,
            "ytick.major.size": 3.5,
            "axes.grid": True,
            "grid.linestyle": "--",
            "grid.linewidth": 0.5,
            "grid.alpha": 0.65,
            "lines.linewidth": 1.6,
            "lines.markersize": 6,
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def _savefig(fig: plt.Figure, stem: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    png = FIG_DIR / f"{stem}.png"
    pdf = FIG_DIR / f"{stem}.pdf"
    fig.savefig(png, dpi=300)
    fig.savefig(pdf, dpi=300)
    print(f"  Saved {png.name} and {pdf.name}")


def _floor_ber(results: SimulationResults) -> NDArray[np.float64]:
    return np.maximum(results.ber, 0.5 / np.maximum(results.n_bits_per_snr, 1))


def _snr_index(results: SimulationResults, snr_db: float) -> int:
    return int(np.argmin(np.abs(results.snr_db - snr_db)))


def plot_delay_doppler_heatmap(
    y_dd: NDArray[np.complex128],
    config: SimConfig,
    tx_pilot_loc: tuple[int, int] | None = None,
) -> plt.Figure:
    """2-D colormap of the received Delay-Doppler magnitude (dB) — radar self-echo."""
    mag_db = 20.0 * np.log10(np.abs(y_dd) + 1e-15)
    mag_db -= np.max(mag_db)

    delay_us = np.arange(config.M) * config.delay_resolution_s * 1e6
    doppler_khz = np.arange(config.N) * config.doppler_resolution_hz / 1e3

    fig, ax = plt.subplots(figsize=(6.8, 4.8))
    mesh = ax.pcolormesh(
        doppler_khz,
        delay_us,
        mag_db,
        cmap="viridis",
        shading="nearest",
        vmin=-40.0,
        vmax=0.0,
        rasterized=True,
    )
    cbar = fig.colorbar(mesh, ax=ax, pad=0.02)
    cbar.set_label("Normalized magnitude (dB)")
    ax.set_xlabel("Doppler (kHz)")
    ax.set_ylabel(r"Delay ($\mu$s)")
    ax.set_title("Received Delay–Doppler grid (radar self-echo)")

    if tx_pilot_loc is not None:
        ell_p, k_p = tx_pilot_loc
        ax.plot(
            doppler_khz[k_p],
            delay_us[ell_p],
            marker="x",
            color="white",
            markersize=8,
            markeredgewidth=1.4,
            linestyle="none",
            label="Tx pilot location",
        )
        ell_t = (ell_p + config.target_delay_s / config.delay_resolution_s) % config.M
        k_t = (k_p + config.target_doppler_hz / config.doppler_resolution_hz) % config.N

        def _interp_coord(axis: NDArray[np.float64], idx: float) -> float:
            i0 = int(np.floor(idx)) % axis.size
            frac = idx - np.floor(idx)
            i1 = (i0 + 1) % axis.size
            return float((1.0 - frac) * axis[i0] + frac * axis[i1])

        ax.plot(
            _interp_coord(doppler_khz, k_t),
            _interp_coord(delay_us, ell_t),
            marker="o",
            markerfacecolor="none",
            markeredgecolor="tomato",
            markersize=9,
            markeredgewidth=1.3,
            linestyle="none",
            label="Expected two-way echo",
        )
        ax.legend(loc="upper right", framealpha=0.9)

    ax.set_xlim(doppler_khz[0], doppler_khz[-1])
    ax.set_ylim(delay_us[0], delay_us[-1])
    fig.tight_layout()
    return fig


def plot_ber_vs_snr(
    results: SimulationResults,
    ofdm_results: SimulationResults | None = None,
    linear_results: SimulationResults | None = None,
) -> plt.Figure:
    """IEEE-style semilogy BER curve with optional ablation overlays and Wilson band."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))

    def _draw(
        res: SimulationResults,
        *,
        color: str,
        marker: str,
        linestyle: str,
        label: str,
        fill: bool = False,
        facecolor: str = "white",
    ) -> None:
        ber = _floor_ber(res)
        ax.semilogy(
            res.snr_db,
            ber,
            marker=marker,
            color=color,
            linestyle=linestyle,
            markerfacecolor=facecolor,
            markeredgewidth=1.3,
            label=label,
        )
        if fill and res.ber_ci_low.size == res.snr_db.size:
            lo = np.maximum(res.ber_ci_low, 1e-12)
            hi = np.maximum(res.ber_ci_high, lo)
            ax.fill_between(res.snr_db, lo, hi, color=color, alpha=0.18, linewidth=0)

    _draw(
        results,
        color="#1f4e79",
        marker="s",
        linestyle="-",
        label="OTFS-ISAC, 16-QAM, iterative IC",
        fill=True,
    )
    if linear_results is not None:
        _draw(
            linear_results,
            color="#6a3d9a",
            marker="o",
            linestyle="-",
            label="OTFS-ISAC, 16-QAM, linear MMSE",
            fill=False,
        )
    if ofdm_results is not None:
        _draw(
            ofdm_results,
            color="#c45c26",
            marker="^",
            linestyle="--",
            label="OFDM (no ICI mitigation), 16-QAM",
            fill=False,
            facecolor="#c45c26",
        )

    ax.set_xlabel("Received SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("Communication performance over the high-mobility V2V channel")
    ax.set_xlim(float(results.snr_db.min()) - 1.0, float(results.snr_db.max()) + 1.0)
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.legend(loc="upper right")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_radar_rmse(results: SimulationResults) -> plt.Figure:
    """Two-panel radar RMSE versus SNR with IQR bars and CRLB reference."""
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(6.4, 6.4))
    snr = results.snr_db
    crlb_r = results.extra.get("crlb_range_m")
    crlb_v = results.extra.get("crlb_velocity_mps")

    def _rmse_panel(
        ax: plt.Axes,
        rmse: NDArray[np.float64],
        iqr: NDArray[np.float64],
        crlb: NDArray[np.float64] | None,
        *,
        color: str,
        marker: str,
        ylabel: str,
        crlb_label: str,
        series_label: str,
    ) -> None:
        y = np.maximum(rmse, 1e-4)
        ax.semilogy(
            snr,
            y,
            marker=marker,
            color=color,
            markerfacecolor="white",
            markeredgewidth=1.3,
            label=series_label,
        )
        if iqr.size == snr.size:
            half = np.maximum(iqr / 2.0, 0.0)
            lo = np.minimum(half, np.maximum(y - 1e-4, 0.0))
            ax.errorbar(
                snr,
                y,
                yerr=np.vstack([lo, half]),
                fmt="none",
                ecolor=color,
                elinewidth=1.0,
                capsize=2.5,
                alpha=0.75,
            )
        if crlb is not None and crlb.size == snr.size:
            ax.semilogy(
                snr,
                np.maximum(crlb, 1e-6),
                linestyle="--",
                color="0.35",
                linewidth=1.3,
                label=crlb_label,
            )
        ax.set_ylabel(ylabel)
        ax.legend(loc="upper right")

    _rmse_panel(
        axes[0],
        results.range_rmse_m,
        results.range_iqr_m,
        crlb_r,
        color="#9b2d30",
        marker="o",
        ylabel="Range RMSE (m)",
        crlb_label="CRLB (range)",
        series_label="Range RMSE",
    )
    axes[0].set_title("Radar estimation RMSE versus SNR")
    _rmse_panel(
        axes[1],
        results.velocity_rmse_mps,
        results.velocity_iqr_mps,
        crlb_v,
        color="#2e7d32",
        marker="D",
        ylabel="Velocity RMSE (m/s)",
        crlb_label="CRLB (velocity)",
        series_label="Velocity RMSE",
    )
    axes[1].set_xlabel("Received SNR (dB)")

    for ax in axes:
        ax.set_xlim(float(snr.min()) - 1.0, float(snr.max()) + 1.0)
        ax.set_axisbelow(True)

    fig.tight_layout()
    return fig


def plot_blockage_comparison(
    off: SimulationResults,
    on: SimulationResults,
) -> plt.Figure:
    """BER and range RMSE with mmWave V2V blockage off vs on."""
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.0))
    axes[0].semilogy(
        off.snr_db, _floor_ber(off), marker="s", color="#1f4e79",
        markerfacecolor="white", label="Blockage OFF",
    )
    axes[0].semilogy(
        on.snr_db, _floor_ber(on), marker="o", color="#c45c26",
        linestyle="--", label="Blockage ON (p=0.15)",
    )
    axes[0].set_xlabel("Received SNR (dB)")
    axes[0].set_ylabel("Bit error rate")
    axes[0].set_title("Communication BER")
    axes[0].legend(loc="upper right")
    axes[0].yaxis.set_major_locator(LogLocator(base=10.0, numticks=8))

    axes[1].semilogy(
        off.snr_db, np.maximum(off.range_rmse_m, 1e-4), marker="s", color="#1f4e79",
        markerfacecolor="white", label="Blockage OFF",
    )
    axes[1].semilogy(
        on.snr_db, np.maximum(on.range_rmse_m, 1e-4), marker="o", color="#c45c26",
        linestyle="--", label="Blockage ON (p=0.15)",
    )
    axes[1].set_xlabel("Received SNR (dB)")
    axes[1].set_ylabel("Range RMSE (m)")
    axes[1].set_title("Radar ranging")
    axes[1].legend(loc="upper right")
    fig.suptitle("mmWave V2V blockage (20 dB extra NLOS loss)", y=1.02, fontsize=11)
    for ax in axes:
        ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_adaptive_ridge(
    series: list[tuple[str, SimulationResults, str, str]],
) -> plt.Figure:
    """BER vs SNR for fixed-ridge vs adaptive-ridge at multiple velocities."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    for label, res, color, style in series:
        ax.semilogy(
            res.snr_db,
            _floor_ber(res),
            linestyle=style,
            color=color,
            marker="s" if "adaptive" in label.lower() else "o",
            markerfacecolor="white",
            markeredgewidth=1.2,
            label=label,
        )
    ax.set_xlabel("Received SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("Adaptive vs fixed MMSE ridge across mobility")
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.legend(loc="upper right")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_empirical_tracking(
    true_r: np.ndarray,
    est_r: np.ndarray,
    true_v: np.ndarray,
    est_v: np.ndarray,
    scenario: int | str | None = None,
    tracked_r: np.ndarray | None = None,
    tracked_v: np.ndarray | None = None,
) -> plt.Figure:
    """Two-panel trajectory: GPS, raw OTFS, and optional Kalman track."""
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(6.4, 6.2))
    frames = np.arange(len(true_r))
    if scenario is None:
        title = "Empirical Radar Tracking (DeepSense 6G V2V)"
    else:
        title = f"Empirical Radar Tracking (DeepSense 6G V2V Scenario {scenario})"

    axes[0].plot(frames, true_r, color="black", linestyle="--", linewidth=1.5, label="True GPS range")
    axes[0].scatter(
        frames, est_r, facecolors="none", edgecolors="#9b2d30", s=15,
        linewidths=1.0, label="OTFS raw estimate",
    )
    if tracked_r is not None:
        axes[0].plot(frames, tracked_r, color="#1f4e79", linewidth=1.7, label="Kalman tracked")
    axes[0].set_ylabel("Range (m)")
    axes[0].set_title(title)
    axes[0].legend(loc="upper right")

    axes[1].plot(frames, true_v, color="black", linestyle="--", linewidth=1.5, label="True GPS velocity")
    axes[1].scatter(
        frames, est_v, facecolors="none", edgecolors="#2e7d32", s=15,
        linewidths=1.0, label="OTFS raw estimate",
    )
    if tracked_v is not None:
        axes[1].plot(frames, tracked_v, color="#1f4e79", linewidth=1.7, label="Kalman tracked")
    axes[1].set_xlabel("Frame Index")
    axes[1].set_ylabel("Relative Velocity (m/s)")
    axes[1].legend(loc="upper right")

    for ax in axes:
        ax.set_xlim(frames[0], frames[-1])
        ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_snr_timeseries(emp: EmpiricalResult, scenario: int | str | None = None) -> plt.Figure:
    """Per-frame realized comm and radar SNR under the Phase-2 power mode."""
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    frames = np.arange(len(emp.comm_snr_db))
    ax.plot(frames, emp.comm_snr_db, color="#1f4e79", label="Comm SNR")
    ax.plot(frames, emp.radar_snr_db, color="#9b2d30", linestyle="--", label="Radar SNR")
    title = "Realized SNR along the DeepSense trajectory"
    if scenario is not None:
        title = f"{title} (Scenario {scenario})"
    ax.set_title(title)
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("SNR (dB)")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_predictive_architecture() -> plt.Figure:
    """Block diagram of the GPS-predictive DFRC pipeline."""
    fig, ax = plt.subplots(figsize=(8.8, 3.6))
    ax.axis("off")
    labels = [
        "GPS trajectory\nhistory",
        "Kalman\npredictor",
        "Doppler/beam\npre-compensation",
        "OTFS-DFRC\ntransmitter",
        "mmWave V2V\nchannel",
        "Residual radar/\ncomm receiver",
    ]
    xs = np.linspace(0.04, 0.82, len(labels))
    for x, label in zip(xs, labels):
        box = FancyBboxPatch(
            (x, 0.34),
            0.12,
            0.28,
            boxstyle="round,pad=0.02,rounding_size=0.02",
            linewidth=1.0,
            facecolor="white",
            edgecolor="black",
            transform=ax.transAxes,
        )
        ax.add_patch(box)
        ax.text(x + 0.06, 0.48, label, ha="center", va="center", transform=ax.transAxes)
    for i in range(len(xs) - 1):
        ax.annotate(
            "",
            xy=(xs[i + 1], 0.48),
            xytext=(xs[i] + 0.12, 0.48),
            xycoords=ax.transAxes,
            arrowprops=dict(arrowstyle="->", lw=1.2),
        )
    ax.set_title("GPS-enhanced predictive DFRC architecture")
    fig.tight_layout()
    return fig


def plot_gps_trajectory_heatmap(
    scenario36: "pd.DataFrame",
    scenario38: "pd.DataFrame",
) -> plt.Figure:
    """Plot the paired unit trajectories from the aggregated GPS scenarios."""
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.0), sharex=False, sharey=False)
    for ax, frame, title in zip(
        axes,
        (scenario36, scenario38),
        ("Scenario 36", "Scenario 38"),
    ):
        speed = np.abs(frame["v_rel_mps"].to_numpy(dtype=np.float64))
        ax.scatter(frame["lon_u1"], frame["lat_u1"], c=speed, s=4, cmap="viridis", alpha=0.55, label="Unit 1")
        ax.scatter(frame["lon_u2"], frame["lat_u2"], c=speed, s=4, cmap="plasma", alpha=0.35, label="Unit 2")
        ax.set_title(title)
        ax.set_xlabel("Longitude (deg)")
        ax.set_ylabel("Latitude (deg)")
        ax.legend(loc="best")
    fig.suptitle("DeepSense GPS trajectories used for predictive DFRC", y=1.02, fontsize=11)
    fig.tight_layout()
    return fig


def plot_predictive_ber(sweep: PredictiveSweepResult) -> plt.Figure:
    """Baseline vs GPS-proposed BER comparison."""
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.semilogy(
        sweep.snr_db,
        np.maximum(sweep.baseline_ber, 1e-6),
        marker="o",
        color="#c45c26",
        linestyle="--",
        label="Baseline DFRC",
    )
    ax.semilogy(
        sweep.snr_db,
        np.maximum(sweep.proposed_ber, 1e-6),
        marker="s",
        color="#1f4e79",
        linestyle="-",
        markerfacecolor="white",
        label="GPS-predictive DFRC",
    )
    ax.set_xlabel("Received SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("BER improvement from proactive Doppler pre-compensation")
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.legend(loc="upper right")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_predictive_rmse_vs_velocity(results: list[PredictiveScenarioResult]) -> plt.Figure:
    """Range RMSE magnitude versus relative velocity for baseline and proposed DFRC."""
    fig, ax = plt.subplots(figsize=(6.6, 4.6))
    vel_all = np.concatenate([np.abs(res.true_velocities_mps) for res in results])
    rmse_base_all = np.concatenate([np.abs(res.baseline_range_error_m) for res in results])
    rmse_prop_all = np.concatenate([np.abs(res.proposed_range_error_m) for res in results])

    order = np.argsort(vel_all)
    vel_sorted = vel_all[order]
    base_sorted = rmse_base_all[order]
    prop_sorted = rmse_prop_all[order]
    window = max(len(vel_sorted) // 20, 5)
    kernel = np.ones(window, dtype=np.float64) / window
    base_smooth = np.convolve(base_sorted, kernel, mode="same")
    prop_smooth = np.convolve(prop_sorted, kernel, mode="same")

    ax.scatter(vel_all, rmse_base_all, s=8, alpha=0.18, color="#c45c26", label="Baseline samples")
    ax.scatter(vel_all, rmse_prop_all, s=8, alpha=0.18, color="#1f4e79", label="Proposed samples")
    ax.plot(vel_sorted, base_smooth, color="#c45c26", linestyle="--", linewidth=2.0, label="Baseline trend")
    ax.plot(vel_sorted, prop_smooth, color="#1f4e79", linewidth=2.0, label="Proposed trend")
    ax.set_xlabel("Relative velocity (m/s)")
    ax.set_ylabel("Absolute range error (m)")
    ax.set_title("Radar ranging error versus relative velocity")
    ax.legend(loc="upper left", ncol=2)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_prediction_accuracy(results: list[PredictiveScenarioResult]) -> plt.Figure:
    """Prediction residuals across trajectory frames."""
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    palette = ("#1f4e79", "#9b2d30", "#2e7d32", "#6a1b9a")
    for res, color in zip(results, palette):
        err = res.predicted_velocities_mps - res.true_velocities_mps
        frames = np.arange(err.size)
        ax.plot(frames, err, linewidth=1.4, label=f"{res.scenario_name} residual", color=color)
    ax.axhline(0.0, color="0.25", linestyle="--", linewidth=1.0)
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("Velocity prediction error (m/s)")
    ax.set_title("Kalman / IMM predictor residual along the GPS trajectory")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_imm_gating(results: list[PredictiveScenarioResult]) -> plt.Figure:
    """Uncertainty-gating weight from the regime-aware IMM predictor."""
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    colors = ("#1f4e79", "#9b2d30")
    plotted = False
    for res, color in zip(results, colors):
        if res.blend_weight is None:
            continue
        ax.plot(
            np.arange(res.blend_weight.size),
            res.blend_weight,
            color=color,
            linewidth=1.4,
            label=res.scenario_name,
        )
        plotted = True
    ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("Pre-compensation blend weight")
    ax.set_title("IMM uncertainty gating (1 = full GPS pre-comp)")
    if plotted:
        ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_predictive_beam_gain(results: list[ControlReplayResult]) -> plt.Figure:
    """One-way |AF|^2 (dB) for lag-1 reactive steer vs GRU vs genie."""
    fig, ax = plt.subplots(figsize=(6.6, 3.8))
    rec = next((r for r in results if r.control_mode == "unified"), results[0])
    frames = np.arange(rec.ula_power_one_way.size)
    genie = np.ones_like(rec.ula_power_one_way)
    ax.plot(
        frames,
        10.0 * np.log10(np.maximum(rec.ula_power_lag1, 1e-12)),
        color="#9b2d30",
        label="Lag-1 reactive",
    )
    ax.plot(
        frames,
        10.0 * np.log10(np.maximum(rec.ula_power_one_way, 1e-12)),
        color="#1f4e79",
        label="GRU steer (C5)",
    )
    ax.plot(frames, 10.0 * np.log10(genie), color="0.3", linestyle="--", label="Genie (true azimuth)")
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("One-way array factor (dB)")
    ax.set_title("Predictive beam alignment vs reactive lag-1")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_unified_ber_gain(sweeps: list[ControlSweepResult]) -> plt.Figure:
    """BER vs SNR for the five control-mode ablation."""
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    styles = {
        "reactive_nobeam": ("#7f7f7f", "-", "C1 reactive, boresight"),
        "reactive_beam_power": ("#9b2d30", "-", "C2 reactive beam+power"),
        "pred_doppler": ("#2e7d32", "--", "C3 predictive Doppler"),
        "pred_beam_power": ("#6a1b9a", "-", "C4 predictive beam+power"),
        "unified": ("#1f4e79", "-", "C5 unified proactive"),
    }
    for sw in sweeps:
        color, ls, label = styles.get(sw.control_mode, ("black", "-", sw.control_mode))
        ber = np.maximum(sw.ber, 0.5 / 1e6)
        ax.semilogy(sw.snr_db, ber, color=color, linestyle=ls, marker="o", label=label)
    ax.set_xlabel("Target comm SNR (dB)")
    ax.set_ylabel("Bit error rate")
    ax.set_title("Proactive control ablation (held-out GPS scenario)")
    ax.legend(loc="upper right", fontsize=7.5)
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def plot_ablation_table(replays: list[ControlReplayResult]) -> plt.Figure:
    """Matplotlib table: BER, range RMSE, azimuth RMSE, mean AF."""
    fig, ax = plt.subplots(figsize=(7.2, 2.8))
    ax.axis("off")
    labels = {
        "reactive_nobeam": "C1 reactive nobeam",
        "reactive_beam_power": "C2 reactive beam",
        "pred_doppler": "C3 pred. Doppler",
        "pred_beam_power": "C4 pred. beam+P",
        "unified": "C5 unified",
    }
    cells = []
    for rec in replays:
        cells.append(
            [
                labels.get(rec.control_mode, rec.control_mode),
                f"{rec.ber:.3e}",
                f"{rec.range_rmse_m:.3f}",
                f"{rec.azimuth_rmse_deg:.2f}",
                f"{rec.mean_af_db:.2f}",
            ]
        )
    table = ax.table(
        cellText=cells,
        colLabels=["Mode", "BER", "Range RMSE (m)", "Az RMSE (deg)", "Mean AF (dB)"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1.0, 1.4)
    ax.set_title("Phase 4 ablation at 20 dB (held-out scenario)", pad=16)
    fig.tight_layout()
    return fig


def plot_azimuth_prediction_error(rec: ControlReplayResult) -> plt.Figure:
    """Wrapped azimuth error (deg) vs time for the GRU forecast."""
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    err_deg = (
        np.arctan2(
            np.sin(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
            np.cos(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
        )
        * 180.0
        / np.pi
    )
    lag_err = (
        np.arctan2(
            np.sin(rec.lag1_azimuth_rad - rec.true_azimuth_rad),
            np.cos(rec.lag1_azimuth_rad - rec.true_azimuth_rad),
        )
        * 180.0
        / np.pi
    )
    frames = np.arange(err_deg.size)
    ax.plot(frames, lag_err, color="#9b2d30", linewidth=1.2, label="Lag-1 reactive")
    ax.plot(frames, err_deg, color="#1f4e79", linewidth=1.4, label="GRU forecast")
    ax.set_xlabel("Frame Index")
    ax.set_ylabel("Azimuth error (deg)")
    ax.set_title("Azimuth prediction error vs reactive lag")
    ax.legend(loc="best")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def run_identity_check(config: SimConfig) -> None:
    """Sanity-check that ISFFT / Heisenberg / Wigner / SFFT is unitary."""
    rng = np.random.default_rng(0)
    mse = otfs_roundtrip_mse(config, rng)
    print(f"OTFS identity round-trip MSE (no channel): {mse:.3e}")
    if mse > 1e-20:
        print("  WARNING: round-trip error is larger than numerical noise.")
    else:
        print("  Transforms verified.")


def _print_ber_table(
    label: str,
    results: SimulationResults,
    snr_db: float = 30.0,
) -> None:
    idx = _snr_index(results, snr_db)
    print(
        f"  {label:40s}  BER @ {results.snr_db[idx]:+.0f} dB = {results.ber[idx]:.4e}"
        f"  (range RMSE {results.range_rmse_m[idx]:.3f} m)"
    )


def main() -> None:
    config = CONFIG
    _apply_ieee_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 72)
    print("OTFS-ISAC mmWave V2V dual-functional waveform simulator")
    print("=" * 72)
    run_identity_check(config)

    mod = OTFSModulator(config)
    print(
        f"\nGrid occupancy: {mod.n_data_symbols} data / "
        f"{int(np.count_nonzero(mod.guard_mask))} guard / "
        f"{int(np.count_nonzero(mod.pilot_mask))} pilot  "
        f"(total {config.M * config.N} bins)"
    )
    print(f"n_monte_carlo = {config.n_monte_carlo}  (override with OTFS_MC_TRIALS)")

    # Isolate equalizer type on Figure 2 (adaptive ridge off).
    cfg_iter = replace(config, use_iterative_equalizer=True, adaptive_ridge=False)
    cfg_lin = replace(config, use_iterative_equalizer=False, adaptive_ridge=False)

    print("\n" + "=" * 72)
    print("PHASE 1a: OTFS iterative IC")
    print("=" * 72)
    results = run_monte_carlo(cfg_iter, verbose=True, collect_snapshot=True)

    print("\n" + "=" * 72)
    print("PHASE 1b: OTFS linear MMSE ablation")
    print("=" * 72)
    results_lin = run_monte_carlo(cfg_lin, verbose=True, collect_snapshot=False)

    print("\n" + "=" * 72)
    print("PHASE 1c: OFDM baseline")
    print("=" * 72)
    results_ofdm = run_ofdm_monte_carlo(config, verbose=True)

    print("\nBER / RMSE at high SNR")
    _print_ber_table("OTFS iterative IC", results)
    _print_ber_table("OTFS linear MMSE", results_lin)
    _print_ber_table("OFDM (no ICI mitigation)", results_ofdm)

    print("\nGenerating IEEE figures (Phase 1)...")
    if results.snapshot_dd is not None:
        loc = results.snapshot_tx.pilot_loc if results.snapshot_tx is not None else config.pilot_loc
        fig_dd = plot_delay_doppler_heatmap(results.snapshot_dd, config, loc)
        _savefig(fig_dd, "fig1_delay_doppler_heatmap")
        plt.close(fig_dd)

    fig_ber = plot_ber_vs_snr(results, ofdm_results=results_ofdm, linear_results=results_lin)
    _savefig(fig_ber, "fig2_ber_vs_snr")
    plt.close(fig_ber)

    fig_rmse = plot_radar_rmse(results)
    _savefig(fig_rmse, "fig3_radar_rmse_vs_snr")
    plt.close(fig_rmse)

    print("\n" + "=" * 72)
    print("PHASE 1d: Blockage ON vs OFF")
    print("=" * 72)
    cfg_blk = replace(cfg_iter, blockage_enabled=True)
    results_blk = run_monte_carlo(cfg_blk, verbose=True, collect_snapshot=False)
    fig_blk = plot_blockage_comparison(results, results_blk)
    _savefig(fig_blk, "fig6_blockage_off_vs_on")
    plt.close(fig_blk)

    print("\n" + "=" * 72)
    print("PHASE 1e: Adaptive vs fixed ridge (60 and 120 km/h)")
    print("=" * 72)
    ridge_series: list[tuple[str, SimulationResults, str, str]] = []
    colors = {60.0: "#1f4e79", 120.0: "#9b2d30"}
    for vel in (60.0, 120.0):
        cfg_fix = replace(
            cfg_iter, target_velocity_kmh=vel, adaptive_ridge=False, mmse_ridge=0.10
        )
        cfg_adp = replace(cfg_iter, target_velocity_kmh=vel, adaptive_ridge=True)
        print(f"\n--- {vel:.0f} km/h, fixed ridge ---")
        res_fix = run_monte_carlo(cfg_fix, verbose=True, collect_snapshot=False)
        print(f"\n--- {vel:.0f} km/h, adaptive ridge ---")
        res_adp = run_monte_carlo(cfg_adp, verbose=True, collect_snapshot=False)
        ridge_series.append((f"Fixed ridge, {vel:.0f} km/h", res_fix, colors[vel], "-"))
        ridge_series.append((f"Adaptive ridge, {vel:.0f} km/h", res_adp, colors[vel], "--"))
    fig_adp = plot_adaptive_ridge(ridge_series)
    _savefig(fig_adp, "fig7_adaptive_ridge")
    plt.close(fig_adp)

    # ---------------------------------------------------------
    # PHASE 2: DeepSense 6G Empirical Validation
    # ---------------------------------------------------------
    print("\n" + "=" * 72)
    print("PHASE 2: DeepSense 6G Empirical Validation")
    print("=" * 72)

    i20 = _snr_index(results, 20.0)
    meas_r = float(max(results.range_mae_m[i20], 0.15))
    meas_v = float(max(results.velocity_mae_mps[i20], 0.15))
    print(
        f"Kalman R from Phase-1 MAE @ 20 dB: range {meas_r:.3f} m, vel {meas_v:.3f} m/s "
        f"(RMSE was {results.range_rmse_m[i20]:.3f} m / {results.velocity_rmse_mps[i20]:.3f} m/s)"
    )

    # Keep Phase-1 / Phase-2 headline tables uncorrected even if a bias pickle exists.
    # Companion corrected curves come from scripts.train_radar_bias (fig25).
    bias_path = ROOT / "models" / "radar_bias_ridge.pkl"
    ridge_path = ROOT / "models" / "adaptive_ridge_gbr.pkl"
    cfg_emp = replace(
        config,
        use_iterative_equalizer=True,
        adaptive_ridge=True,
        adaptive_ridge_mode="learned" if ridge_path.exists() else "polynomial",
        radar_bias_model_path=None,
        use_array_factor=True,
        use_measured_beam_power=True,
    )
    deepsense_scenarios = (
        {
            "id": 36,
            "stem": "fig4_empirical_tracking_scenario36",
            "snr_stem": "fig8_snr_timeseries_scenario36",
        },
        {
            "id": 38,
            "stem": "fig5_empirical_tracking_scenario38",
            "snr_stem": "fig9_snr_timeseries_scenario38",
        },
    )

    n_ran = 0
    for spec in deepsense_scenarios:
        mat_path = find_deepsense_mat(spec["id"], ROOT)
        if mat_path is None:
            print(f"\nSkipping Scenario {spec['id']}: dataset MAT not found in repo or Downloads.")
            continue

        print(f"\n--- Scenario {spec['id']} (fixed_snr) ---")
        emp = run_empirical_validation(
            cfg_emp,
            mat_path=mat_path,
            snr_db=20.0,
            max_frames=500,
            power_mode="fixed_snr",
            meas_std_range_m=meas_r,
            meas_std_vel_mps=meas_v,
        )
        fig_emp = plot_empirical_tracking(
            emp.true_ranges_m,
            emp.estimated_ranges_m,
            emp.true_velocities_mps,
            emp.estimated_velocities_mps,
            scenario=spec["id"],
            tracked_r=emp.tracked_ranges_m,
            tracked_v=emp.tracked_velocities_mps,
        )
        _savefig(fig_emp, spec["stem"])
        plt.close(fig_emp)

        print(f"\n--- Scenario {spec['id']} (fixed_ptx) ---")
        emp_ptx = run_empirical_validation(
            cfg_emp,
            mat_path=mat_path,
            snr_db=20.0,
            max_frames=500,
            power_mode="fixed_ptx",
            meas_std_range_m=meas_r,
            meas_std_vel_mps=meas_v,
        )
        fig_snr = plot_snr_timeseries(emp_ptx, scenario=spec["id"])
        _savefig(fig_snr, spec["snr_stem"])
        plt.close(fig_snr)
        n_ran += 1

    if n_ran == 0:
        print("\nSkipping Phase 2: no DeepSense MAT files were found.")

    print("\n" + "=" * 72)
    print("PHASE 3: GPS-Predictive DFRC")
    print("=" * 72)
    try:
        traj36 = load_or_build_trajectory(ROOT, "scenario36")
        traj38 = load_or_build_trajectory(ROOT, "scenario38")
        traj36.attrs["scenario_name"] = "Scenario 36"
        traj38.attrs["scenario_name"] = "Scenario 38"

        pred_cfg = replace(
            config,
            use_iterative_equalizer=True,
            adaptive_ridge=True,
            adaptive_ridge_mode="learned" if ridge_path.exists() else "polynomial",
            radar_bias_model_path=None,
            use_array_factor=True,
        )
        # Eq. 19 correction: split-ramp is the default after the radar
        # Doppler add-back fix.  IMM + gating is now also run (Figures 15-16).
        replay36 = run_predictive_replay(
            pred_cfg, traj36, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        replay38 = run_predictive_replay(
            pred_cfg, traj38, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        sweep36 = run_predictive_ber_sweep(
            pred_cfg, traj36, max_frames=100, precomp_mode="split"
        )
        imm36 = run_predictive_replay_regime_aware(
            pred_cfg, traj36, snr_db=20.0, max_frames=220, precomp_mode="split"
        )
        imm38 = run_predictive_replay_regime_aware(
            pred_cfg, traj38, snr_db=20.0, max_frames=220, precomp_mode="split"
        )

        print(
            f"Scenario 36 predictive RMSE: range {replay36.proposed_range_rmse_m:.3f} m "
            f"vs baseline {replay36.baseline_range_rmse_m:.3f} m | "
            f"prediction RMSE {replay36.prediction_rmse_mps:.3f} m/s"
        )
        print(
            f"Scenario 38 predictive RMSE: range {replay38.proposed_range_rmse_m:.3f} m "
            f"vs baseline {replay38.baseline_range_rmse_m:.3f} m | "
            f"prediction RMSE {replay38.prediction_rmse_mps:.3f} m/s"
        )
        print(
            f"Scenario 36 IMM RMSE: range {imm36.proposed_range_rmse_m:.3f} m | "
            f"prediction RMSE {imm36.prediction_rmse_mps:.3f} m/s"
        )
        print(
            f"Scenario 38 IMM RMSE: range {imm38.proposed_range_rmse_m:.3f} m | "
            f"prediction RMSE {imm38.prediction_rmse_mps:.3f} m/s"
        )

        fig_arch = plot_predictive_architecture()
        _savefig(fig_arch, "fig10_predictive_dfrc_architecture")
        plt.close(fig_arch)

        fig_traj = plot_gps_trajectory_heatmap(traj36, traj38)
        _savefig(fig_traj, "fig11_gps_trajectory_heatmap")
        plt.close(fig_traj)

        fig_pred_ber = plot_predictive_ber(sweep36)
        _savefig(fig_pred_ber, "fig12_predictive_ber_vs_snr")
        plt.close(fig_pred_ber)

        fig_rmse_vel = plot_predictive_rmse_vs_velocity([replay36, replay38])
        _savefig(fig_rmse_vel, "fig13_radar_rmse_vs_relative_velocity")
        plt.close(fig_rmse_vel)

        fig_pred_acc = plot_prediction_accuracy([replay36, replay38, imm36, imm38])
        _savefig(fig_pred_acc, "fig14_prediction_accuracy")
        plt.close(fig_pred_acc)

        fig_imm_r = plot_predictive_rmse_vs_velocity([imm36, imm38])
        _savefig(fig_imm_r, "fig15_imm_radar_rmse_vs_relative_velocity")
        plt.close(fig_imm_r)

        fig_gate = plot_imm_gating([imm36, imm38])
        _savefig(fig_gate, "fig16_imm_gating_weight")
        plt.close(fig_gate)
    except Exception as exc:
        print(f"Skipping Phase 3 predictive DFRC due to error: {exc}")

    print("\n" + "=" * 72)
    print("PHASE 4: Predictive beam / power / Doppler control")
    print("=" * 72)
    try:
        from src.data_generator import save_windows_npz, windows_from_trajectory
        from src.ml_predictor import checkpoint_is_sincos, save_checkpoint, train_multitask_gru

        traj36 = load_or_build_trajectory(ROOT, "scenario36")
        traj38 = load_or_build_trajectory(ROOT, "scenario38")
        try:
            traj39 = load_or_build_trajectory(ROOT, "scenario39")
            traj39.attrs["scenario_name"] = "Scenario 39"
            eval_traj = traj39
            eval_label = "held-out Scenario 39"
        except Exception:
            traj39 = None
            eval_traj = traj38
            eval_label = "Scenario 38 (39 unavailable)"
        traj36.attrs["scenario_name"] = "Scenario 36"
        traj38.attrs["scenario_name"] = "Scenario 38"
        window = config.history_window_samples
        rate = config.gps_update_rate_hz
        ml_dir = ROOT / "data" / "ml"
        ml_dir.mkdir(parents=True, exist_ok=True)
        x36, y36, idx36, h36 = windows_from_trajectory(traj36, window=window, gps_rate_hz=rate)
        x38, y38, idx38, h38 = windows_from_trajectory(traj38, window=window, gps_rate_hz=rate)
        save_windows_npz(
            ml_dir / "s36_train.npz", x36, y36, idx36, horizons_s=h36, scenario_name="scenario36", window=window
        )
        save_windows_npz(
            ml_dir / "s38_train.npz", x38, y38, idx38, horizons_s=h38, scenario_name="scenario38", window=window
        )
        if traj39 is not None:
            x39, y39, idx39, h39 = windows_from_trajectory(traj39, window=window, gps_rate_hz=rate)
            save_windows_npz(
                ml_dir / "s39_train.npz", x39, y39, idx39, horizons_s=h39, scenario_name="scenario39", window=window
            )
        else:
            x39 = y39 = h39 = None

        model_path = ROOT / config.ml_model_path
        if checkpoint_is_sincos(model_path):
            print(f"Using existing sin/cos GRU checkpoint {model_path}")
        else:
            if model_path.exists():
                print(
                    f"Existing checkpoint {model_path} is not a sin/cos-azimuth "
                    "model; retraining."
                )
            if x39 is not None and x39.shape[0] > 0:
                print("Training horizon-conditioned GRU on 36+38 (validate on 39)...")
                x_tr = np.concatenate([x36, x38], axis=0)
                y_tr = np.concatenate([y36, y38], axis=0)
                h_tr = np.concatenate([h36, h38], axis=0)
                model, meta = train_multitask_gru(
                    x_tr,
                    y_tr,
                    horizons_s=h_tr,
                    val_features=x39,
                    val_targets=y39,
                    val_horizons_s=h39,
                    epochs=30,
                    seed=config.rng_seed,
                    horizon_ref_s=1.0 / rate,
                )
            else:
                print("Training horizon-conditioned GRU on 36 (validate on 38)...")
                model, meta = train_multitask_gru(
                    x36,
                    y36,
                    horizons_s=h36,
                    val_features=x38,
                    val_targets=y38,
                    val_horizons_s=h38,
                    epochs=30,
                    seed=config.rng_seed,
                    horizon_ref_s=1.0 / rate,
                )
            save_checkpoint(model_path, model, meta)
            print(f"Saved {model_path}")

        phase4_cfg = replace(
            config,
            use_array_factor=True,
            n_array_elements=32,
            use_ml_predictor=True,
            ml_model_path=str(model_path),
            use_iterative_equalizer=True,
            adaptive_ridge=True,
            radar_bias_model_path=None,
        )
        n_replay = 120
        n_sweep = 60
        replays = []
        for mode in CONTROL_MODES:
            print(f"  Control mode {mode} @ 20 dB ({eval_label})...")
            rec = run_control_replay(
                phase4_cfg,
                eval_traj,
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay,
                precomp_mode="split",
                ml_model_path=model_path,
            )
            replays.append(rec)
            print(
                f"    BER={rec.ber:.3e}  range RMSE={rec.range_rmse_m:.3f} m  "
                f"az RMSE={rec.azimuth_rmse_deg:.2f} deg  AF={rec.mean_af_db:.2f} dB"
            )

        # Linear CTR baseline on the same eval trajectory (C4/C5 matter most).
        for mode in ("pred_beam_power", "unified"):
            print(f"  Linear baseline {mode} @ 20 dB...")
            rec_l = run_control_replay(
                phase4_cfg,
                eval_traj,
                control_mode=mode,
                predictor_type="linear",
                snr_db=20.0,
                max_frames=n_replay,
                precomp_mode="split",
            )
            print(
                f"    BER={rec_l.ber:.3e}  az RMSE={rec_l.azimuth_rmse_deg:.2f} deg  "
                f"AF={rec_l.mean_af_db:.2f} dB"
            )

        sweeps = []
        for mode in CONTROL_MODES:
            print(f"  BER sweep {mode}...")
            sweeps.append(
                run_control_ber_sweep(
                    phase4_cfg,
                    eval_traj,
                    control_mode=mode,
                    predictor_type="ml",
                    max_frames=n_sweep,
                    precomp_mode="split",
                    ml_model_path=model_path,
                )
            )

        fig17 = plot_predictive_beam_gain(replays)
        _savefig(fig17, "fig17_predictive_beam_gain")
        plt.close(fig17)
        fig18 = plot_unified_ber_gain(sweeps)
        _savefig(fig18, "fig18_unified_ber_gain")
        plt.close(fig18)
        fig19 = plot_ablation_table(replays)
        _savefig(fig19, "fig19_ablation_table")
        plt.close(fig19)
        unified = next(r for r in replays if r.control_mode == "unified")
        fig20 = plot_azimuth_prediction_error(unified)
        _savefig(fig20, "fig20_azimuth_prediction_error")
        plt.close(fig20)
    except Exception as exc:
        print(f"Skipping Phase 4 proactive control due to error: {exc}")

    np.savez(
        FIG_DIR.parent / "monte_carlo_results.npz",
        snr_db=results.snr_db,
        ber=results.ber,
        ber_linear_mmse=results_lin.ber,
        ber_ofdm_baseline=results_ofdm.ber,
        ber_ci_low=results.ber_ci_low,
        ber_ci_high=results.ber_ci_high,
        range_rmse_m=results.range_rmse_m,
        velocity_rmse_mps=results.velocity_rmse_mps,
        range_mae_m=results.range_mae_m,
        velocity_mae_mps=results.velocity_mae_mps,
        range_iqr_m=results.range_iqr_m,
        velocity_iqr_mps=results.velocity_iqr_mps,
        n_bits_per_snr=results.n_bits_per_snr,
        radar_snr_db=results.extra.get("radar_snr_db", np.array([])),
        crlb_range_m=results.extra.get("crlb_range_m", np.array([])),
        crlb_velocity_mps=results.extra.get("crlb_velocity_mps", np.array([])),
        ber_blockage_on=results_blk.ber,
        range_rmse_blockage_on=results_blk.range_rmse_m,
    )
    print(f"\nNumerical results saved to {FIG_DIR.parent / 'monte_carlo_results.npz'}")
    print("Done.")


if __name__ == "__main__":
    main()
