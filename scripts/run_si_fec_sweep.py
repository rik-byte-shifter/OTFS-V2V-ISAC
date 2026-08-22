"""Phase-1 companion sweeps: SI cancellation and Hamming FEC.

Does not replace the headline uncoded / ideal-SI Phase-1 tables in main.py.

    python -m scripts.run_si_fec_sweep
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import SimConfig
from src.simulation import run_monte_carlo

FIG_DIR = ROOT / "results" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

SI_LEVELS = (None, 80.0, 60.0, 40.0)


def main() -> None:
    # Allow a lighter companion run via OTFS_MC_TRIALS; default keeps campaign size.
    base = SimConfig(
        use_iterative_equalizer=True,
        adaptive_ridge=False,
        radar_bias_model_path=None,
        use_hamming_fec=False,
        si_cancellation_db=None,
    )
    print(f"n_monte_carlo = {base.n_monte_carlo}")

    si_results = {}
    for si in SI_LEVELS:
        label = "ideal" if si is None else f"{si:g}dB"
        print(f"\n=== SI cancellation = {label} ===")
        res = run_monte_carlo(
            replace(base, si_cancellation_db=si),
            verbose=True,
            collect_snapshot=False,
        )
        si_results[label] = {
            "snr_db": res.snr_db.tolist(),
            "ber": res.ber.tolist(),
            "range_rmse_m": res.range_rmse_m.tolist(),
            "velocity_rmse_mps": res.velocity_rmse_mps.tolist(),
        }

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6))
    colors = {"ideal": "#1f4e79", "80dB": "#2a9d8f", "60dB": "#e9c46a", "40dB": "#9b2d30"}
    for label, data in si_results.items():
        c = colors.get(label, "black")
        axes[0].semilogy(data["snr_db"], np.maximum(data["ber"], 1e-6), marker="o", color=c, label=label)
        axes[1].semilogy(data["snr_db"], np.maximum(data["range_rmse_m"], 1e-3), marker="o", color=c, label=label)
    axes[0].set_xlabel("SNR (dB)")
    axes[0].set_ylabel("BER")
    axes[0].set_title("SI sensitivity — BER")
    axes[0].legend(fontsize=8)
    axes[1].set_xlabel("SNR (dB)")
    axes[1].set_ylabel("Range RMSE (m)")
    axes[1].set_title("SI sensitivity — range RMSE")
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig23_si_sensitivity.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig23_si_sensitivity.pdf", bbox_inches="tight")
    plt.close(fig)

    print("\n=== Hamming FEC ON (ideal SI) ===")
    uncoded = run_monte_carlo(base, verbose=True, collect_snapshot=False)
    coded = run_monte_carlo(replace(base, use_hamming_fec=True), verbose=True, collect_snapshot=False)

    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    ax.semilogy(uncoded.snr_db, np.maximum(uncoded.ber, 1e-6), "o-", color="#1f4e79", label="Uncoded")
    ax.semilogy(coded.snr_db, np.maximum(coded.ber, 1e-6), "s--", color="#9b2d30", label="Hamming (7,4)")
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("BER")
    ax.set_title("Coded vs uncoded BER (companion)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig24_coded_ber.png", dpi=300, bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig24_coded_ber.pdf", bbox_inches="tight")
    plt.close(fig)

    out = {
        "si": si_results,
        "uncoded_ber": {"snr_db": uncoded.snr_db.tolist(), "ber": uncoded.ber.tolist()},
        "coded_ber": {"snr_db": coded.snr_db.tolist(), "ber": coded.ber.tolist()},
        "n_monte_carlo": int(base.n_monte_carlo),
        "otfs_mc_trials_env": os.environ.get("OTFS_MC_TRIALS"),
    }
    (ROOT / "results" / "si_fec_sweep.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Wrote results/si_fec_sweep.json and fig23/fig24")


if __name__ == "__main__":
    main()
