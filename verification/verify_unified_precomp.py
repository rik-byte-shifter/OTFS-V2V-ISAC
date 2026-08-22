"""Sanity checks for unified pre-compensation, causal windows, and replay ingest."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.array_factor import ula_power_gain
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.data_generator import assert_causal_windows, windows_from_arrays
from src.gps_predictor import GPSVelocityPredictor, prediction_from_state
from src.predictive_simulation import _ingest_predictor


def test_causal_windows() -> None:
    n, w = 80, 30
    t = np.arange(n, dtype=np.float64)
    r = 50.0 + 0.2 * t
    v = np.full(n, 12.0)
    az = 0.05 * t
    x, y, idx, horizons = windows_from_arrays(
        r, v, az, window=w, horizon_steps=(1,), timestamps_s=t
    )
    assert_causal_windows(x, idx, w)
    for k, i in enumerate(idx):
        assert i == w + k
        np.testing.assert_allclose(x[k, -1, 0], r[i - 1])
        np.testing.assert_allclose(y[k, 0], r[i])
        assert i not in range(i - w, i)
        np.testing.assert_allclose(horizons[k], t[i] - t[i - 1], rtol=1e-6)
    x3, y3, idx3, h3 = windows_from_arrays(r, v, az, window=w, horizon_steps=(1, 2, 3), timestamps_s=t)
    assert x3.shape[0] == 3 * (n - w - 3 + 1)
    assert h3.min() > 0.0
    print("causal windows: ok")


def test_ula_genie_and_hpbw() -> None:
    true = 0.2
    assert abs(ula_power_gain(true, true, n_elements=32) - 1.0) < 1e-12
    hpbw = 0.886 / 32.0
    g_hpbw = ula_power_gain(true, true + hpbw, n_elements=32)
    assert g_hpbw < 0.6
    two_end = g_hpbw * g_hpbw
    assert two_end < g_hpbw
    print(f"ULA genie=1, one-HPBW one-way gain={g_hpbw:.3f}, two-end={two_end:.3f}: ok")


def test_forecast_does_not_rewrite_geometry() -> None:
    cfg = SimConfig(target_range_m=40.0, target_velocity_kmh=72.0, use_array_factor=True, n_array_elements=32)
    ch = HighMobilityChannel(cfg)
    rng = np.random.default_rng(0)
    forecast = prediction_from_state(cfg.carrier_freq_hz, 80.0, 5.0, 0.1, azimuth_rad=0.4)
    s = np.ones(64, dtype=np.complex128)
    _r_c, _r_r, _nv, realiz = ch.apply_with_unified_precomp(
        s,
        20.0,
        rng,
        forecast,
        azimuth_true_rad=0.1,
        precomp_mode="none",
        p_tx_policy="predicted",
    )
    assert abs(realiz.radar_delays_samples[0] - cfg.target_delay_s * cfg.sample_rate_hz) < 1e-6
    p_oracle = cfg.tx_power_w_for_comm_snr(20.0)
    p_pred = cfg.tx_power_w_for_comm_snr(20.0, range_m=80.0)
    assert p_pred != p_oracle
    assert abs(realiz.p_tx_w - p_pred) / p_pred < 1e-9
    print("unified apply: true delay, P_tx from forecast range: ok")


def test_replay_predict_before_ingest() -> None:
    class Probe:
        def __init__(self) -> None:
            self.ingested: list[float] = []
            self.predict_seen: list[tuple[float, ...]] = []

        def ingest(self, ts, r, v, azimuth_rad=None) -> None:
            self.ingested.append(float(ts))

        def predict_horizon(self, horizon_s: float):
            self.predict_seen.append(tuple(self.ingested))
            return prediction_from_state(28e9, 1.0, 1.0, horizon_s, 0.0)

    p = Probe()
    ts = np.arange(10, dtype=np.float64)
    warmup = 3
    for i in range(warmup):
        _ingest_predictor(p, ts[i], 10.0, 1.0, 0.0)
    for i in range(warmup, 10):
        p.predict_horizon(0.1)
        assert ts[i] not in p.ingested
        _ingest_predictor(p, ts[i], 10.0, 1.0, 0.0)
    print("replay causality (predict then ingest): ok")


def test_kalman_lag1_azimuth() -> None:
    filt = GPSVelocityPredictor(carrier_hz=28e9)
    filt.ingest(0.0, 40.0, 10.0, azimuth_rad=0.3)
    filt.ingest(0.1, 41.0, 10.0, azimuth_rad=0.35)
    pred = filt.predict_horizon(0.1)
    assert abs(pred.predicted_azimuth_rad - 0.35) < 1e-12
    print("Kalman lag-1 azimuth copy: ok")


if __name__ == "__main__":
    test_causal_windows()
    test_ula_genie_and_hpbw()
    test_forecast_does_not_rewrite_geometry()
    test_replay_predict_before_ingest()
    test_kalman_lag1_azimuth()
    print("\nAll unified-precomp checks passed.")
