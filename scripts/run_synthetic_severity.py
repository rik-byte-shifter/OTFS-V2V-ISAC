"""Synthetic turning-severity sweep (secondary figure, not the headline claim).

    python -m scripts.run_synthetic_severity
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
from src.predictive_simulation import run_control_replay
from src.synthetic_trajectory import generate_brake_trajectory, generate_maneuver_trajectory

FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

TURN_RATES = (5.0, 15.0, 30.0)
MODES = ("reactive_beam_power", "pred_beam_power", "unified")


def main() -> None:
    cfg = SimConfig(
        use_array_factor=True,
        n_array_elements=32,
        use_iterative_equalizer=True,
        adaptive_ridge=True,
        radar_bias_model_path=None,
        ml_model_path="models/gps_gru.pth",
    )
    model_path = ROOT / cfg.ml_model_path
    if not model_path.is_file():
        raise SystemExit(f"Missing {model_path}; run scripts.train_gps_predictor first.")

    rows = []
    for rate in TURN_RATES:
        traj = generate_maneuver_trajectory(turn_rate_deg_s=rate, seed=cfg.rng_seed)
        traj.attrs["scenario_name"] = f"synth_{rate:g}dps"
        print(f"\nTurn rate {rate:g} deg/s, {len(traj)} frames")
        for mode in MODES:
            for ptype in ("ml", "linear"):
                if mode == "reactive_beam_power" and ptype == "linear":
                    # Lag-1 policy is predictor-agnostic; run once.
                    continue
                p = "linear" if mode == "reactive_beam_power" else ptype
                # C2 uses lag-1; still need some predictor for the ingest API.
                rec = run_control_replay(
                    replace(cfg, use_ml_predictor=(p == "ml")),
                    traj,
                    control_mode=mode,
                    predictor_type=p if mode != "reactive_beam_power" else "linear",
                    snr_db=20.0,
                    max_frames=min(120, len(traj)),
                    ml_model_path=model_path,
                )
                label = "lag1" if mode == "reactive_beam_power" else ptype
                rows.append(
                    {
                        "turn_rate_deg_s": rate,
                        "mode": mode,
                        "predictor": label,
                        "ber": rec.ber,
                        "mean_af_db": rec.mean_af_db,
                        "azimuth_rmse_deg": rec.azimuth_rmse_deg,
                        "range_rmse_m": rec.range_rmse_m,
                    }
                )
                print(f"  {mode}/{label}: BER={rec.ber:.3e} AF={rec.mean_af_db:.2f} dB")

    # Brake event (no azimuth dynamics).
    brake = generate_brake_trajectory(seed=cfg.rng_seed)
    brake.attrs["scenario_name"] = "synth_brake"
    brake_rows = []
    for mode in MODES:
        for ptype in ("ml", "linear"):
            if mode == "reactive_beam_power" and ptype == "ml":
                continue
            rec = run_control_replay(
                cfg,
                brake,
                control_mode=mode,
                predictor_type="linear" if mode == "reactive_beam_power" else ptype,
                snr_db=20.0,
                max_frames=min(120, len(brake)),
                ml_model_path=model_path,
            )
            brake_rows.append(
                {
                    "mode": mode,
                    "predictor": "lag1" if mode == "reactive_beam_power" else ptype,
                    "ber": rec.ber,
                    "mean_af_db": rec.mean_af_db,
                    "range_rmse_m": rec.range_rmse_m,
                    "velocity_rmse_mps": rec.velocity_rmse_mps,
                }
            )

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6))
    for pred, color, marker in (("lag1", "#9b2d30", "o"), ("ml", "#1f4e79", "s"), ("linear", "#2a9d8f", "^")):
        xs, bers, afs = [], [], []
        for rate in TURN_RATES:
            # Prefer unified for predictive; lag1 from C2.
            mode = "reactive_beam_power" if pred == "lag1" else "unified"
            hit = next(
                (r for r in rows if r["turn_rate_deg_s"] == rate and r["mode"] == mode and r["predictor"] == pred),
                None,
            )
            if hit is None and pred != "lag1":
                hit = next(
                    (
                        r
                        for r in rows
                        if r["turn_rate_deg_s"] == rate
                        and r["mode"] == "pred_beam_power"
                        and r["predictor"] == pred
                    ),
                    None,
                )
            if hit is None:
                continue
            xs.append(rate)
            bers.append(hit["ber"])
            afs.append(hit["mean_af_db"])
        if not xs:
            continue
        axes[0].semilogy(xs, np.maximum(bers, 1e-6), color=color, marker=marker, label=pred)
        axes[1].plot(xs, afs, color=color, marker=marker, label=pred)
    axes[0].set_xlabel("Turn rate (deg/s)")
    axes[0].set_ylabel("BER @ 20 dB")
    axes[0].set_title("BER vs turning severity")
    axes[0].legend(fontsize=8)
    axes[1].set_xlabel("Turn rate (deg/s)")
    axes[1].set_ylabel("Mean AF (dB)")
    axes[1].set_title("Array factor vs turning severity")
    axes[1].legend(fontsize=8)
    fig.suptitle("Synthetic complement (not headline DeepSense result)", y=1.02)
    fig.tight_layout()
    stem = "fig22_ber_af_vs_turn_rate"
    fig.savefig(FIG_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / f"{stem}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {stem}")

    out = {"turn_sweep": rows, "brake": brake_rows}
    (ROOT / "results" / "synthetic_severity.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
