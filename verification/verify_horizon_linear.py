"""Checks for horizon-conditioned GRU and linear CTR baseline."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.gps_predictor import LinearExtrapolationPredictor
from src.ml_predictor import FEATURE_DIM, MultiTaskGPSPredictor
from src.synthetic_trajectory import generate_maneuver_trajectory


def test_linear_tracks_constant_turn() -> None:
    omega = np.deg2rad(15.0)
    dt = 0.1
    pred = LinearExtrapolationPredictor(carrier_hz=28e9, rate_window=5)
    az = 0.0
    r, v = 40.0, 12.0
    for k in range(12):
        pred.ingest(k * dt, r, v, azimuth_rad=az)
        az = float(np.arctan2(np.sin(az + omega * dt), np.cos(az + omega * dt)))
        r += 0.1
    out = pred.predict_horizon(0.2)
    expected = float(np.arctan2(np.sin(az + omega * 0.2), np.cos(az + omega * 0.2)))
    # Last ingested az is one step behind the loop's current az.
    # After loop, last history az = az_before_last_update... Recalculate carefully.
    # Re-simulate expected from predictor history.
    rows = list(pred.history)
    az_last = rows[-1][3]
    expected = float(np.arctan2(np.sin(az_last + omega * 0.2), np.cos(az_last + omega * 0.2)))
    err = abs(
        np.arctan2(
            np.sin(out.predicted_azimuth_rad - expected),
            np.cos(out.predicted_azimuth_rad - expected),
        )
    )
    assert err < np.deg2rad(1.0), f"linear az error {np.rad2deg(err):.2f} deg"
    print(f"linear CTR azimuth track: err={np.rad2deg(err):.3f} deg ok")


def test_gru_horizon_changes_output() -> None:
    import torch

    torch.manual_seed(0)
    model = MultiTaskGPSPredictor(hidden_size=32, n_layers=2)
    model.eval()
    x = torch.randn(2, 30, FEATURE_DIM)
    with torch.no_grad():
        m1, _ = model.forward(x, torch.tensor([0.1, 0.1]))
        m2, _ = model.forward(x, torch.tensor([0.3, 0.3]))
    delta = float((m1 - m2).abs().mean())
    assert delta > 1e-6, "horizon must change GRU head outputs"
    print(f"GRU horizon conditioning: mean abs delta={delta:.4f} ok")


def test_synthetic_maneuver_has_turn_rate() -> None:
    traj = generate_maneuver_trajectory(turn_rate_deg_s=30.0, seed=1)
    assert len(traj) > 50
    az = traj["azimuth_rad"].to_numpy()
    t = traj["timestamp_s"].to_numpy()
    rate = np.abs(np.diff(np.unwrap(az)) / np.diff(t)) * 180.0 / np.pi
    assert np.quantile(rate, 0.9) > 10.0
    print(f"synthetic turn p90 rate={np.quantile(rate, 0.9):.1f} deg/s ok")


def test_scenario_map_includes_37_39() -> None:
    from src.gps_aggregator import build_default_scenario_map

    m = build_default_scenario_map(ROOT)
    assert "scenario37" in m and "scenario39" in m
    print("scenario map 37/39: ok")


def test_single_horizon_window_count() -> None:
    from src.data_generator import DEFAULT_HORIZON_STEPS, N_FEATURES, N_TARGETS, windows_from_arrays

    n = 200
    r = np.linspace(20.0, 40.0, n)
    v = np.full(n, 12.0)
    az = np.linspace(0.0, 0.5, n)
    t = np.arange(n, dtype=np.float64) * 0.1
    x_m, y_m, _, _ = windows_from_arrays(
        r, v, az, window=30, horizon_steps=DEFAULT_HORIZON_STEPS, timestamps_s=t
    )
    x_1, _, _, _ = windows_from_arrays(
        r, v, az, window=30, horizon_steps=(1,), timestamps_s=t
    )
    assert x_1.shape[0] > 0
    assert x_m.shape[-1] == N_FEATURES == 5, x_m.shape
    assert y_m.shape[-1] == N_TARGETS == 4, y_m.shape
    # Multi-horizon emits one sample per H in (1,2,3) per history end.
    ratio = x_m.shape[0] / x_1.shape[0]
    assert 2.5 <= ratio <= 3.5, f"expected ~3x samples, got ratio={ratio:.2f}"
    print(f"single-horizon window count: multi/h1={ratio:.2f} ok")
    # sin^2 + cos^2 = 1 on both features (cols 2,3) and targets (cols 2,3).
    feat_norm = x_m[:, -1, 2] ** 2 + x_m[:, -1, 3] ** 2
    tgt_norm = y_m[:, 2] ** 2 + y_m[:, 3] ** 2
    assert np.allclose(feat_norm, 1.0, atol=1e-6)
    assert np.allclose(tgt_norm, 1.0, atol=1e-6)
    print("sin/cos unit-circle encoding: ok")


if __name__ == "__main__":
    test_linear_tracks_constant_turn()
    test_gru_horizon_changes_output()
    test_synthetic_maneuver_has_turn_rate()
    test_scenario_map_includes_37_39()
    test_single_horizon_window_count()
    print("\nAll horizon/linear checks passed.")
