"""Train horizon-conditioned multi-task GRU GPS predictors.

Default paper checkpoint: train 36+38, validate on 39 (multi-horizon).
Sanity checkpoint: train 36, validate on 38.
Ablations:
  - single-horizon (H=1 only): ``models/gps_gru_h1.pth``
  - urban->urban 38->39: ``models/gps_gru_38to39.pth``
  - hybrid residual CTR+GRU: ``models/gps_gru_hybrid.pth``

    python -m scripts.train_gps_predictor
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.config import SimConfig
from src.data_generator import load_windows_npz, save_windows_npz, windows_from_trajectory
from src.hybrid_predictor import evaluate_hybrid_predictions, train_hybrid_residual_gru
from src.ml_predictor import (
    checkpoint_is_sincos,
    evaluate_predictions,
    load_checkpoint,
    save_checkpoint,
    train_multitask_gru,
)
from src.predictive_simulation import load_or_build_trajectory

ROOT = Path(__file__).resolve().parent.parent
ML_DIR = ROOT / "data" / "ml"
MODEL_PATH = ROOT / "models" / "gps_gru.pth"
MODEL_36TO38 = ROOT / "models" / "gps_gru_36to38.pth"
MODEL_H1 = ROOT / "models" / "gps_gru_h1.pth"
MODEL_38TO39 = ROOT / "models" / "gps_gru_38to39.pth"
MODEL_HYBRID = ROOT / "models" / "gps_gru_hybrid.pth"


def _is_sincos_ckpt(path: Path) -> bool:
    """True if ``path`` is a saved sin/cos-azimuth checkpoint (safe to reuse)."""
    return checkpoint_is_sincos(path)


def _is_hybrid_ckpt(path: Path) -> bool:
    """True if ``path`` is a saved hybrid residual CTR+GRU checkpoint."""
    meta_path = path.with_suffix(".json")
    if not path.exists() or not meta_path.exists():
        return False
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return (
        bool(meta.get("horizon_conditioned"))
        and meta.get("azimuth_encoding") == "sincos"
        and meta.get("predictor_kind") == "hybrid_residual_ctr"
    )


def _cross(meta: dict, key: str) -> dict | None:
    value = (meta.get("cross_scenario") or {}).get(key)
    return value if isinstance(value, dict) else None


def _load_or_build(short: str, scenario: str, window: int, gps_rate_hz: float):
    npz = ML_DIR / f"{short}_train.npz"
    if npz.exists():
        try:
            return load_windows_npz(npz)
        except ValueError as exc:
            print(f"Stale window cache {npz}: {exc}\nRebuilding.", flush=True)
            npz.unlink(missing_ok=True)
    frame = load_or_build_trajectory(ROOT, scenario)
    x, y, idx, h = windows_from_trajectory(frame, window=window, gps_rate_hz=gps_rate_hz)
    save_windows_npz(
        npz, x, y, idx, horizons_s=h, scenario_name=scenario, window=window
    )
    return x, y, idx, h


def _windows_h1(scenario: str, window: int, gps_rate_hz: float):
    """In-memory single-horizon windows; does not overwrite multi-horizon npz."""
    frame = load_or_build_trajectory(ROOT, scenario)
    return windows_from_trajectory(
        frame,
        window=window,
        gps_rate_hz=gps_rate_hz,
        horizon_steps=(1,),
    )


def main() -> None:
    cfg = SimConfig()
    window = cfg.history_window_samples
    rate = cfg.gps_update_rate_hz
    x36, y36, _, h36 = _load_or_build("s36", "scenario36", window, rate)
    x38, y38, _, h38 = _load_or_build("s38", "scenario38", window, rate)
    x39, y39, _, h39 = _load_or_build("s39", "scenario39", window, rate)
    if x36.shape[0] == 0 or x38.shape[0] == 0:
        raise SystemExit("Need Scenario 36 and 38 windows. Run scripts.build_gps_windows first.")

    # Sanity: train 36 -> val 38 (compare against pre-horizon-fix campaign).
    if _is_sincos_ckpt(MODEL_36TO38):
        print(f"Skipping sanity train; reusing {MODEL_36TO38}", flush=True)
        model_s, meta_s = load_checkpoint(MODEL_36TO38)
        metrics_36to38 = _cross(meta_s, "train36_test38")
        if metrics_36to38 is None:
            metrics_36to38 = evaluate_predictions(model_s, x38, y38, meta_s, horizons_s=h38)
            meta_s["cross_scenario"] = {"train36_test38": metrics_36to38}
            save_checkpoint(MODEL_36TO38, model_s, meta_s)
    else:
        print(f"Sanity train on 36 ({x36.shape[0]}), validate on 38 ({x38.shape[0]})", flush=True)
        model_s, meta_s = train_multitask_gru(
            x36,
            y36,
            horizons_s=h36,
            val_features=x38,
            val_targets=y38,
            val_horizons_s=h38,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_36TO38, model_s, meta_s)
        metrics_36to38 = evaluate_predictions(model_s, x38, y38, meta_s, horizons_s=h38)
        print("Held-out Scenario 38:", json.dumps(metrics_36to38, indent=2), flush=True)
        meta_s["cross_scenario"] = {"train36_test38": metrics_36to38}
        save_checkpoint(MODEL_36TO38, model_s, meta_s)
        print(f"Saved sanity checkpoint to {MODEL_36TO38}", flush=True)

    # Paper default: train 36+38 -> val 39.
    if x39.shape[0] == 0:
        print("Scenario 39 missing; saving 36-only model as default gps_gru.pth")
        save_checkpoint(MODEL_PATH, model_s, meta_s)
        return

    if _is_sincos_ckpt(MODEL_PATH):
        print(f"Skipping paper train; reusing {MODEL_PATH}", flush=True)
        model, meta = load_checkpoint(MODEL_PATH)
        metrics_39 = _cross(meta, "train36plus38_test39")
        metrics_38_id = _cross(meta, "train36plus38_test38")
        if metrics_39 is None:
            metrics_39 = evaluate_predictions(model, x39, y39, meta, horizons_s=h39)
        if metrics_38_id is None:
            metrics_38_id = evaluate_predictions(model, x38, y38, meta, horizons_s=h38)
        meta["cross_scenario"] = {
            "train36_test38": metrics_36to38,
            "train36plus38_test39": metrics_39,
            "train36plus38_test38": metrics_38_id,
        }
    else:
        x_train = np.concatenate([x36, x38], axis=0)
        y_train = np.concatenate([y36, y38], axis=0)
        h_train = np.concatenate([h36, h38], axis=0)
        print(
            f"Paper train on 36+38 ({x_train.shape[0]} windows), validate on 39 ({x39.shape[0]})",
            flush=True,
        )
        model, meta = train_multitask_gru(
            x_train,
            y_train,
            horizons_s=h_train,
            val_features=x39,
            val_targets=y39,
            val_horizons_s=h39,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_PATH, model, meta)
        metrics_39 = evaluate_predictions(model, x39, y39, meta, horizons_s=h39)
        metrics_38_id = evaluate_predictions(model, x38, y38, meta, horizons_s=h38)
        print("Held-out Scenario 39:", json.dumps(metrics_39, indent=2), flush=True)
        print("In-distribution Scenario 38:", json.dumps(metrics_38_id, indent=2), flush=True)
        meta["cross_scenario"] = {
            "train36_test38": metrics_36to38,
            "train36plus38_test39": metrics_39,
            "train36plus38_test38": metrics_38_id,
        }
        path = save_checkpoint(MODEL_PATH, model, meta)
        print(f"Saved default (train 36+38) model to {path}", flush=True)

    # Ablation: single-horizon (H=1) only, same 36+38 -> 39 split.
    print("\n=== Ablation: single-horizon H=1 train 36+38 -> 39 ===", flush=True)
    if _is_sincos_ckpt(MODEL_H1):
        print(f"Skipping H=1 train; reusing {MODEL_H1}", flush=True)
        model_h1, meta_h1 = load_checkpoint(MODEL_H1)
        metrics_h1 = _cross(meta_h1, "train36plus38_test39_h1")
        if metrics_h1 is None:
            x36_h1, y36_h1, _, h36_h1 = _windows_h1("scenario36", window, rate)
            x38_h1, y38_h1, _, h38_h1 = _windows_h1("scenario38", window, rate)
            x39_h1, y39_h1, _, h39_h1 = _windows_h1("scenario39", window, rate)
            metrics_h1 = evaluate_predictions(model_h1, x39_h1, y39_h1, meta_h1, horizons_s=h39_h1)
            meta_h1.setdefault("cross_scenario", {})["train36plus38_test39_h1"] = metrics_h1
            save_checkpoint(MODEL_H1, model_h1, meta_h1)
    else:
        x36_h1, y36_h1, _, h36_h1 = _windows_h1("scenario36", window, rate)
        x38_h1, y38_h1, _, h38_h1 = _windows_h1("scenario38", window, rate)
        x39_h1, y39_h1, _, h39_h1 = _windows_h1("scenario39", window, rate)
        x_h1 = np.concatenate([x36_h1, x38_h1], axis=0)
        y_h1 = np.concatenate([y36_h1, y38_h1], axis=0)
        h_h1 = np.concatenate([h36_h1, h38_h1], axis=0)
        print(
            f"H=1 train on 36+38 ({x_h1.shape[0]} windows), validate on 39 ({x39_h1.shape[0]})",
            flush=True,
        )
        model_h1, meta_h1 = train_multitask_gru(
            x_h1,
            y_h1,
            horizons_s=h_h1,
            val_features=x39_h1,
            val_targets=y39_h1,
            val_horizons_s=h39_h1,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_H1, model_h1, meta_h1)
        metrics_h1 = evaluate_predictions(model_h1, x39_h1, y39_h1, meta_h1, horizons_s=h39_h1)
        print("H=1 held-out Scenario 39:", json.dumps(metrics_h1, indent=2), flush=True)
        meta_h1["cross_scenario"] = {
            "train36plus38_test39_h1": metrics_h1,
            "train36plus38_test39_multih": metrics_39,
        }
        meta_h1["horizon_steps"] = [1]
        save_checkpoint(MODEL_H1, model_h1, meta_h1)
        print(f"Saved single-horizon ablation to {MODEL_H1}", flush=True)

    # Ablation: urban-only train 38 -> test 39 (multi-horizon).
    print("\n=== Ablation: urban->urban train 38 -> 39 ===", flush=True)
    if _is_sincos_ckpt(MODEL_38TO39):
        print(f"Skipping urban 38->39 train; reusing {MODEL_38TO39}", flush=True)
        model_u, meta_u = load_checkpoint(MODEL_38TO39)
        metrics_38to39 = _cross(meta_u, "train38_test39")
        if metrics_38to39 is None:
            metrics_38to39 = evaluate_predictions(model_u, x39, y39, meta_u, horizons_s=h39)
            meta_u.setdefault("cross_scenario", {})["train38_test39"] = metrics_38to39
            save_checkpoint(MODEL_38TO39, model_u, meta_u)
    else:
        print(f"Urban train on 38 ({x38.shape[0]}), validate on 39 ({x39.shape[0]})", flush=True)
        model_u, meta_u = train_multitask_gru(
            x38,
            y38,
            horizons_s=h38,
            val_features=x39,
            val_targets=y39,
            val_horizons_s=h39,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
        )
        save_checkpoint(MODEL_38TO39, model_u, meta_u)
        metrics_38to39 = evaluate_predictions(model_u, x39, y39, meta_u, horizons_s=h39)
        print("Urban 38->39 held-out Scenario 39:", json.dumps(metrics_38to39, indent=2), flush=True)
        meta_u["cross_scenario"] = {
            "train38_test39": metrics_38to39,
            "train36plus38_test39": metrics_39,
        }
        save_checkpoint(MODEL_38TO39, model_u, meta_u)
        print(f"Saved urban->urban ablation to {MODEL_38TO39}", flush=True)

    # Fold ablation offline metrics into the paper checkpoint JSON for summaries.
    meta["cross_scenario"]["train36plus38_test39_h1"] = metrics_h1
    meta["cross_scenario"]["train38_test39"] = metrics_38to39
    save_checkpoint(MODEL_PATH, model, meta)

    # Hybrid residual: linear CTR baseline + GRU correction (same 36+38 -> 39 split).
    print("\n=== Hybrid residual CTR+GRU train 36+38 -> 39 ===", flush=True)
    x_train = np.concatenate([x36, x38], axis=0)
    y_train = np.concatenate([y36, y38], axis=0)
    h_train = np.concatenate([h36, h38], axis=0)
    if _is_hybrid_ckpt(MODEL_HYBRID):
        print(f"Skipping hybrid train; reusing {MODEL_HYBRID}", flush=True)
        model_h, meta_h = load_checkpoint(MODEL_HYBRID)
        metrics_hybrid = _cross(meta_h, "train36plus38_test39_hybrid")
        if metrics_hybrid is None:
            metrics_hybrid = evaluate_hybrid_predictions(
                model_h, x39, y39, meta_h, horizons_s=h39
            )
            meta_h.setdefault("cross_scenario", {})["train36plus38_test39_hybrid"] = metrics_hybrid
            save_checkpoint(MODEL_HYBRID, model_h, meta_h)
    else:
        print(
            f"Hybrid train on 36+38 ({x_train.shape[0]} windows), validate on 39 ({x39.shape[0]})",
            flush=True,
        )
        model_h, meta_h = train_hybrid_residual_gru(
            x_train,
            y_train,
            horizons_s=h_train,
            val_features=x39,
            val_targets=y39,
            val_horizons_s=h39,
            epochs=25,
            batch_size=256,
            seed=cfg.rng_seed,
            horizon_ref_s=1.0 / rate,
            gps_dt_s=1.0 / rate,
        )
        save_checkpoint(MODEL_HYBRID, model_h, meta_h)
        metrics_hybrid = evaluate_hybrid_predictions(model_h, x39, y39, meta_h, horizons_s=h39)
        print("Hybrid held-out Scenario 39:", json.dumps(metrics_hybrid, indent=2), flush=True)
        meta_h["cross_scenario"] = {
            "train36plus38_test39_hybrid": metrics_hybrid,
            "train36plus38_test39_multih": metrics_39,
        }
        save_checkpoint(MODEL_HYBRID, model_h, meta_h)
        print(f"Saved hybrid residual checkpoint to {MODEL_HYBRID}", flush=True)

    meta["cross_scenario"]["train36plus38_test39_hybrid"] = metrics_hybrid
    save_checkpoint(MODEL_PATH, model, meta)
    print("Training complete.", flush=True)


if __name__ == "__main__":
    main()
