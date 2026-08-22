"""Phase-4 campaign: horizon-fixed GRU, linear CTR, hybrid residual, Scenarios 37/39.

    python -m scripts.run_phase4_campaign

Writes ``results/phase4_campaign.npz`` and figures fig17-fig21 under
``results/figures/``.
"""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import SimConfig
from src.data_generator import save_windows_npz, windows_from_trajectory
from src.predictive_simulation import (
    CONTROL_MODES,
    bootstrap_control_cis,
    load_or_build_trajectory,
    run_control_ber_sweep,
    run_control_replay,
)
from src.synthetic_trajectory import azimuth_rate_series

FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def _savefig(fig: plt.Figure, stem: str) -> None:
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    print(f"  wrote {stem}")


def _ensure_models(cfg: SimConfig) -> tuple[Path, Path, Path, Path, Path]:
    from scripts.train_gps_predictor import (
        MODEL_36TO38,
        MODEL_38TO39,
        MODEL_H1,
        MODEL_HYBRID,
        MODEL_PATH,
        _is_hybrid_ckpt,
    )

    ml_dir = ROOT / "data" / "ml"
    ml_dir.mkdir(parents=True, exist_ok=True)
    window = cfg.history_window_samples
    rate = cfg.gps_update_rate_hz
    for name, short in (
        ("scenario36", "s36"),
        ("scenario37", "s37"),
        ("scenario38", "s38"),
        ("scenario39", "s39"),
    ):
        try:
            frame = load_or_build_trajectory(ROOT, name)
        except FileNotFoundError as exc:
            print(f"skip windows {name}: {exc}")
            continue
        x, y, idx, h = windows_from_trajectory(frame, window=window, gps_rate_hz=rate)
        save_windows_npz(
            ml_dir / f"{short}_train.npz",
            x,
            y,
            idx,
            horizons_s=h,
            scenario_name=name,
            window=window,
        )

    needed = (MODEL_PATH, MODEL_36TO38, MODEL_H1, MODEL_38TO39)
    if not all(p.exists() for p in needed) or not _is_hybrid_ckpt(MODEL_HYBRID):
        print("Training GRU / hybrid checkpoints (paper + ablations + hybrid)...")
        from scripts.train_gps_predictor import main as train_main

        train_main()
    return MODEL_PATH, MODEL_36TO38, MODEL_H1, MODEL_38TO39, MODEL_HYBRID


def _ablation_table(replays, title: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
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
                f"{labels.get(rec.control_mode, rec.control_mode)} [{rec.predictor_type}]",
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
    table.set_fontsize(7.5)
    table.scale(1.0, 1.3)
    ax.set_title(title, pad=16)
    fig.tight_layout()
    return fig


def _plot_azimuth_rates(frames: dict[str, object]) -> plt.Figure:
    fig, axes = plt.subplots(1, len(frames), figsize=(3.2 * len(frames), 3.4), sharey=True)
    if len(frames) == 1:
        axes = [axes]
    for ax, (name, frame) in zip(axes, frames.items()):
        rate = azimuth_rate_series(frame) * 180.0 / np.pi
        ax.hist(rate, bins=40, color="#1f4e79", alpha=0.85)
        ax.set_title(name)
        ax.set_xlabel("|dθ/dt| (deg/s)")
        ax.axvline(np.median(rate), color="#9b2d30", linestyle="--", label=f"med={np.median(rate):.2f}")
        ax.legend(fontsize=7)
    axes[0].set_ylabel("Count")
    fig.suptitle("Azimuth rate by DeepSense scenario", y=1.02)
    fig.tight_layout()
    return fig


def _replay_row(rec) -> dict:
    return {
        "mode": rec.control_mode,
        "ber": rec.ber,
        "range_rmse_m": rec.range_rmse_m,
        "azimuth_rmse_deg": rec.azimuth_rmse_deg,
        "mean_af_db": rec.mean_af_db,
        "cis": {k: list(v) for k, v in bootstrap_control_cis(rec).items()},
    }


def main() -> None:
    cfg = SimConfig()
    model_path, model_36to38, model_h1, model_38to39, model_hybrid = _ensure_models(cfg)
    phase4_cfg = replace(
        cfg,
        use_array_factor=True,
        n_array_elements=32,
        use_ml_predictor=True,
        ml_model_path=str(model_path),
        use_iterative_equalizer=True,
        adaptive_ridge=True,
        radar_bias_model_path=None,
    )
    n_replay = 80
    n_sweep = 40
    # Multi-seed headline uses fewer frames; sanity/highway keep n_replay.

    trajs = {}
    for name, label in (
        ("scenario36", "S36"),
        ("scenario37", "S37"),
        ("scenario38", "S38"),
        ("scenario39", "S39"),
    ):
        try:
            tr = load_or_build_trajectory(ROOT, name)
            tr.attrs["scenario_name"] = label
            trajs[name] = tr
        except Exception as exc:
            print(f"Missing {name}: {exc}")

    # Azimuth-rate figure.
    if trajs:
        fig21 = _plot_azimuth_rates({k: trajs[k] for k in trajs})
        _savefig(fig21, "fig21_azimuth_rate_by_scenario")
        plt.close(fig21)

    summary: dict = {"seeds": {}, "sanity_38": [], "highway_37": [], "headline_39": {}}

    # Sanity: train-36 model on held-out 38.
    if "scenario38" in trajs:
        print("\n=== Sanity C1-C5 on Scenario 38 (gps_gru_36to38) ===")
        cfg38 = replace(phase4_cfg, ml_model_path=str(model_36to38))
        replays38 = []
        for mode in CONTROL_MODES:
            rec = run_control_replay(
                cfg38,
                trajs["scenario38"],
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay,
                ml_model_path=model_36to38,
            )
            replays38.append(rec)
            print(
                f"  {mode}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB "
                f"azRMSE={rec.azimuth_rmse_deg:.2f}"
            )
            summary["sanity_38"].append(
                {
                    "mode": mode,
                    "ber": rec.ber,
                    "range_rmse_m": rec.range_rmse_m,
                    "azimuth_rmse_deg": rec.azimuth_rmse_deg,
                    "mean_af_db": rec.mean_af_db,
                    "cis": {k: list(v) for k, v in bootstrap_control_cis(rec).items()},
                }
            )
        _savefig(_ablation_table(replays38, "Sanity: S38 with train-36 GRU"), "fig19_ablation_table_s38_sanity")

    # Highway check: train-36 on 37.
    if "scenario37" in trajs:
        print("\n=== Highway C1-C5 on Scenario 37 (gps_gru_36to38) ===")
        cfg37 = replace(phase4_cfg, ml_model_path=str(model_36to38))
        for mode in CONTROL_MODES:
            rec = run_control_replay(
                cfg37,
                trajs["scenario37"],
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay,
                ml_model_path=model_36to38,
            )
            summary["highway_37"].append(
                {
                    "mode": mode,
                    "ber": rec.ber,
                    "range_rmse_m": rec.range_rmse_m,
                    "azimuth_rmse_deg": rec.azimuth_rmse_deg,
                    "mean_af_db": rec.mean_af_db,
                }
            )
            print(f"  {mode}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB")

    # Headline: Scenario 39, GRU + linear + hybrid, multi-seed.
    if "scenario39" not in trajs:
        print("Scenario 39 unavailable; skipping headline Phase 4.")
        (ROOT / "results" / "phase4_campaign.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return

    traj39 = trajs["scenario39"]
    # Multi-seed on S39 is expensive; use 3 seeds x 60 frames while keeping C1-C5.
    seeds = list(range(cfg.rng_seed, cfg.rng_seed + 3))
    n_replay_seed = 60
    print(f"\n=== Headline Scenario 39, seeds {seeds} (max_frames={n_replay_seed}) ===")
    all_gru: dict[str, list] = {m: [] for m in CONTROL_MODES}
    all_lin: dict[str, list] = {m: [] for m in CONTROL_MODES}
    all_hyb: dict[str, list] = {m: [] for m in CONTROL_MODES}
    for seed in seeds:
        print(f"-- seed {seed}")
        cfg_s = replace(phase4_cfg, rng_seed=seed, ml_model_path=str(model_path))
        for mode in CONTROL_MODES:
            rec_g = run_control_replay(
                cfg_s,
                traj39,
                control_mode=mode,
                predictor_type="ml",
                snr_db=20.0,
                max_frames=n_replay_seed,
                ml_model_path=model_path,
            )
            all_gru[mode].append(rec_g)
            # C1/C2 policy ignores the predictor (lag-1 / boresight). Reuse the
            # GRU replay into the linear/hybrid tables for grouping.
            if mode in ("reactive_nobeam", "reactive_beam_power"):
                all_lin[mode].append(rec_g)
                all_hyb[mode].append(rec_g)
                print(
                    f"  {mode}: GRU/lag BER={rec_g.ber:.3e} AF={rec_g.mean_af_db:.2f}"
                )
                continue
            rec_l = run_control_replay(
                cfg_s,
                traj39,
                control_mode=mode,
                predictor_type="linear",
                snr_db=20.0,
                max_frames=n_replay_seed,
            )
            all_lin[mode].append(rec_l)
            rec_h = run_control_replay(
                replace(cfg_s, ml_model_path=str(model_hybrid)),
                traj39,
                control_mode=mode,
                predictor_type="hybrid",
                snr_db=20.0,
                max_frames=n_replay_seed,
                ml_model_path=model_hybrid,
            )
            all_hyb[mode].append(rec_h)
            print(
                f"  {mode}: GRU BER={rec_g.ber:.3e} AF={rec_g.mean_af_db:.2f} | "
                f"LIN BER={rec_l.ber:.3e} AF={rec_l.mean_af_db:.2f} | "
                f"HYB BER={rec_h.ber:.3e} AF={rec_h.mean_af_db:.2f}"
            )

    def _agg(store: dict[str, list]) -> list[dict]:
        rows = []
        for mode, recs in store.items():
            bers = np.array([r.ber for r in recs])
            afs = np.array([r.mean_af_db for r in recs])
            azs = np.array([r.azimuth_rmse_deg for r in recs])
            rms = np.array([r.range_rmse_m for r in recs])
            cis0 = bootstrap_control_cis(recs[0])
            rows.append(
                {
                    "mode": mode,
                    "ber_mean": float(bers.mean()),
                    "ber_std": float(bers.std(ddof=0)),
                    "af_mean": float(afs.mean()),
                    "af_std": float(afs.std(ddof=0)),
                    "az_rmse_mean": float(azs.mean()),
                    "az_rmse_std": float(azs.std(ddof=0)),
                    "range_rmse_mean": float(rms.mean()),
                    "range_rmse_std": float(rms.std(ddof=0)),
                    "bootstrap_seed0": {k: list(v) for k, v in cis0.items()},
                }
            )
        return rows

    summary["headline_39"]["gru"] = _agg(all_gru)
    summary["headline_39"]["linear"] = _agg(all_lin)
    summary["headline_39"]["hybrid"] = _agg(all_hyb)
    summary["seeds"] = seeds

    # Figures from seed-0 GRU (and linear / hybrid overlay in table).
    seed0_gru = [all_gru[m][0] for m in CONTROL_MODES]
    seed0_lin = [all_lin[m][0] for m in CONTROL_MODES]
    seed0_hyb = [all_hyb[m][0] for m in CONTROL_MODES]

    from main import (
        plot_azimuth_prediction_error,
        plot_predictive_beam_gain,
        plot_unified_ber_gain,
    )

    fig17 = plot_predictive_beam_gain(seed0_gru)
    _savefig(fig17, "fig17_predictive_beam_gain")
    plt.close(fig17)

    sweeps = []
    for mode in CONTROL_MODES:
        sweeps.append(
            run_control_ber_sweep(
                replace(phase4_cfg, rng_seed=seeds[0]),
                traj39,
                control_mode=mode,
                predictor_type="ml",
                max_frames=n_sweep,
                ml_model_path=model_path,
            )
        )
    fig18 = plot_unified_ber_gain(sweeps)
    _savefig(fig18, "fig18_unified_ber_gain")
    plt.close(fig18)

    fig19 = _ablation_table(
        seed0_gru + seed0_lin + seed0_hyb,
        "Phase 4 ablation @ 20 dB (S39, seed 0; GRU / linear / hybrid)",
    )
    _savefig(fig19, "fig19_ablation_table")
    plt.close(fig19)

    unified = next(r for r in seed0_gru if r.control_mode == "unified")
    fig20 = plot_azimuth_prediction_error(unified)
    # Overlay linear and hybrid unified azimuth error.
    lin_u = next(r for r in seed0_lin if r.control_mode == "unified")
    hyb_u = next(r for r in seed0_hyb if r.control_mode == "unified")
    ax = fig20.axes[0]
    for rec, color, label in (
        (lin_u, "#2a9d8f", "Linear CTR"),
        (hyb_u, "#e9c46a", "Hybrid CTR+GRU"),
    ):
        err = (
            np.arctan2(
                np.sin(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
                np.cos(rec.predicted_azimuth_rad - rec.true_azimuth_rad),
            )
            * 180.0
            / np.pi
        )
        ax.plot(np.arange(err.size), err, color=color, linewidth=1.2, label=label)
    ax.legend(loc="best")
    _savefig(fig20, "fig20_azimuth_prediction_error")
    plt.close(fig20)

    # Companion ablations: single-horizon, urban 38->39, and hybrid C2/C4.
    n_abl = n_replay_seed
    cfg_abl = replace(phase4_cfg, rng_seed=seeds[0])
    for key, ckpt, label, ptype in (
        ("ablation_h1_39", model_h1, "H=1 GRU", "ml"),
        ("ablation_38to39", model_38to39, "train38->39 GRU", "ml"),
        ("ablation_hybrid_39", model_hybrid, "hybrid CTR+GRU", "hybrid"),
    ):
        print(f"\n=== {label} ablation on Scenario 39 (C2/C4, {n_abl} frames) ===")
        rows = []
        for mode in ("reactive_beam_power", "pred_beam_power"):
            rec = run_control_replay(
                replace(cfg_abl, ml_model_path=str(ckpt)),
                traj39,
                control_mode=mode,
                predictor_type=ptype,  # type: ignore[arg-type]
                snr_db=20.0,
                max_frames=n_abl,
                ml_model_path=ckpt,
            )
            rows.append(_replay_row(rec))
            print(
                f"  {mode}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB "
                f"azRMSE={rec.azimuth_rmse_deg:.2f}"
            )
        summary[key] = rows

    out_json = ROOT / "results" / "phase4_campaign.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    np.savez(
        ROOT / "results" / "phase4_campaign.npz",
        seeds=np.asarray(seeds),
        summary_json=np.asarray(json.dumps(summary)),
    )
    print(f"Wrote {out_json}")


if __name__ == "__main__":
    main()
