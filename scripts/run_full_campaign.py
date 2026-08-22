"""Full project campaign: verify, train, main.py, and all companion sweeps.

    python -m scripts.run_full_campaign

Respects OTFS_MC_TRIALS (default 300).  Writes
``results/full_campaign_summary.json`` and a human-readable
``results/full_campaign_summary.md``.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIG = RESULTS / "figures"
PY = sys.executable

STEPS: list[tuple[str, list[str]]] = [
    ("verify_unified_precomp", [PY, str(ROOT / "verification" / "verify_unified_precomp.py")]),
    ("verify_horizon_linear", [PY, str(ROOT / "verification" / "verify_horizon_linear.py")]),
    ("build_gps_windows", [PY, "-m", "scripts.build_gps_windows"]),
    ("train_gps_predictor", [PY, "-m", "scripts.train_gps_predictor"]),
    ("main_py", [PY, str(ROOT / "main.py")]),
    ("plot_azimuth_rates", [PY, "-m", "scripts.plot_azimuth_rates"]),
    ("run_phase4_campaign", [PY, "-m", "scripts.run_phase4_campaign"]),
    ("run_synthetic_severity", [PY, "-m", "scripts.run_synthetic_severity"]),
    ("run_si_fec_sweep", [PY, "-m", "scripts.run_si_fec_sweep"]),
    ("train_radar_bias", [PY, "-m", "scripts.train_radar_bias"]),
]


def _run(name: str, cmd: list[str], log_path: Path) -> dict:
    print("\n" + "=" * 72, flush=True)
    print(f"STEP: {name}", flush=True)
    print("CMD:", " ".join(cmd), flush=True)
    print("=" * 72, flush=True)
    t0 = time.perf_counter()
    env = os.environ.copy()
    env.setdefault("PYTHONUNBUFFERED", "1")
    env.setdefault("OTFS_HEADLESS", "1")
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"\n\n##### {name} @ {datetime.now(timezone.utc).isoformat()} #####\n")
        log.flush()
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=False,
        )
    elapsed = time.perf_counter() - t0
    row = {
        "step": name,
        "returncode": int(proc.returncode),
        "elapsed_s": round(elapsed, 1),
        "ok": proc.returncode == 0,
    }
    print(f"STEP {name}: rc={proc.returncode} elapsed={elapsed:.1f}s", flush=True)
    return row


def _load_json(path: Path):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _summarize() -> dict:
    phase4 = _load_json(RESULTS / "phase4_campaign.json") or {}
    synth = _load_json(RESULTS / "synthetic_severity.json") or {}
    si = _load_json(RESULTS / "si_fec_sweep.json") or {}
    gru_meta = _load_json(ROOT / "models" / "gps_gru.json") or {}

    figures = sorted(p.name for p in FIG.glob("fig*.png")) if FIG.is_dir() else []
    models = sorted(p.name for p in (ROOT / "models").glob("*") if p.suffix in {".pth", ".pkl", ".json"})

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "otfs_mc_trials": os.environ.get("OTFS_MC_TRIALS", "300 (default)"),
        "figures_png": figures,
        "models": models,
        "gru_cross_scenario": gru_meta.get("cross_scenario"),
        "phase4_headline_39": phase4.get("headline_39"),
        "phase4_sanity_38": phase4.get("sanity_38"),
        "phase4_highway_37": phase4.get("highway_37"),
        "phase4_ablation_h1_39": phase4.get("ablation_h1_39"),
        "phase4_ablation_38to39": phase4.get("ablation_38to39"),
        "phase4_ablation_hybrid_39": phase4.get("ablation_hybrid_39"),
        "synthetic_turn_sweep": synth.get("turn_sweep"),
        "synthetic_brake": synth.get("brake"),
        "si_fec": {
            "n_monte_carlo": si.get("n_monte_carlo"),
            "si_keys": list((si.get("si") or {}).keys()),
            "has_coded": "coded_ber" in si,
        },
        "artifacts": {
            "monte_carlo_results": str(RESULTS / "monte_carlo_results.npz"),
            "phase4_campaign": str(RESULTS / "phase4_campaign.json"),
            "synthetic_severity": str(RESULTS / "synthetic_severity.json"),
            "si_fec_sweep": str(RESULTS / "si_fec_sweep.json"),
        },
    }


def _write_markdown(summary: dict, step_rows: list[dict]) -> Path:
    lines = [
        "# Full campaign summary",
        "",
        f"- Generated (UTC): `{summary['generated_at_utc']}`",
        f"- `OTFS_MC_TRIALS`: `{summary['otfs_mc_trials']}`",
        "",
        "## Steps",
        "",
        "| Step | OK | Return code | Elapsed (s) |",
        "|---|---|---:|---:|",
    ]
    for r in step_rows:
        lines.append(
            f"| `{r['step']}` | {'yes' if r['ok'] else 'NO'} | {r['returncode']} | {r['elapsed_s']} |"
        )

    lines += ["", "## Models", ""]
    for m in summary.get("models") or []:
        lines.append(f"- `{m}`")

    lines += ["", "## Figures (PNG)", ""]
    for f in summary.get("figures_png") or []:
        lines.append(f"- `{f}`")

    h39 = summary.get("phase4_headline_39") or {}
    if h39:
        lines += ["", "## Phase 4 headline (Scenario 39)", ""]
        for tag in ("gru", "linear", "hybrid"):
            rows = h39.get(tag) or []
            if not rows:
                continue
            lines.append(f"### {tag}")
            lines.append("")
            lines.append("| Mode | BER mean±std | AF mean±std (dB) | Az RMSE mean |")
            lines.append("|---|---|---|---|")
            for row in rows:
                lines.append(
                    f"| {row.get('mode')} | "
                    f"{row.get('ber_mean', float('nan')):.3e}±{row.get('ber_std', float('nan')):.3e} | "
                    f"{row.get('af_mean', float('nan')):.2f}±{row.get('af_std', float('nan')):.2f} | "
                    f"{row.get('az_rmse_mean', float('nan')):.2f} |"
                )
            lines.append("")

    for abl_key, abl_title in (
        ("phase4_ablation_h1_39", "Phase 4 ablation: single-horizon H=1 on S39"),
        ("phase4_ablation_38to39", "Phase 4 ablation: urban 38→39 on S39"),
        ("phase4_ablation_hybrid_39", "Phase 4 ablation: hybrid CTR+GRU on S39"),
    ):
        rows = summary.get(abl_key) or []
        if not rows:
            continue
        lines += ["", f"## {abl_title}", ""]
        lines.append("| Mode | BER | AF (dB) | Az RMSE (deg) |")
        lines.append("|---|---|---|---|")
        for row in rows:
            lines.append(
                f"| {row.get('mode')} | "
                f"{row.get('ber', float('nan')):.3e} | "
                f"{row.get('mean_af_db', float('nan')):.2f} | "
                f"{row.get('azimuth_rmse_deg', float('nan')):.2f} |"
            )
        lines.append("")

    cross = summary.get("gru_cross_scenario") or {}
    if cross:
        lines += ["", "## GRU offline metrics", ""]
        lines.append("```json")
        lines.append(json.dumps(cross, indent=2))
        lines.append("```")

    out = RESULTS / "full_campaign_summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main() -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    log_path = RESULTS / "full_campaign_log.txt"
    log_path.write_text(
        f"Full campaign start {datetime.now(timezone.utc).isoformat()}\n"
        f"OTFS_MC_TRIALS={os.environ.get('OTFS_MC_TRIALS', '<default 300>')}\n",
        encoding="utf-8",
    )

    step_rows: list[dict] = []
    failed = False
    for name, cmd in STEPS:
        row = _run(name, cmd, log_path)
        step_rows.append(row)
        if not row["ok"]:
            failed = True
            print(f"STOPPING: step {name} failed (see {log_path})", flush=True)
            break

    summary = _summarize()
    summary["steps"] = step_rows
    summary["failed"] = failed
    json_path = RESULTS / "full_campaign_summary.json"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    md_path = _write_markdown(summary, step_rows)
    print(f"\nSummary JSON: {json_path}", flush=True)
    print(f"Summary MD:   {md_path}", flush=True)
    print(f"Full log:     {log_path}", flush=True)
    if failed:
        raise SystemExit(1)
    print("FULL CAMPAIGN COMPLETE", flush=True)


if __name__ == "__main__":
    main()
