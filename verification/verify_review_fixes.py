"""Smoke tests for review follow-ups: FEC, array factor, SI leakage, MAT loader."""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.array_factor import ula_power_gain
from src.channel import HighMobilityChannel
from src.config import SimConfig
from src.dataset_loader import find_deepsense_mat, get_deepsense_kinematics
from src.fec import decode_hamming74, encode_hamming74, n_info_bits
from src.otfs_modem import OTFSDemodulator, OTFSModulator, otfs_roundtrip_mse
from src.simulation import run_single_trial


def test_hamming() -> None:
    rng = np.random.default_rng(0)
    info = rng.integers(0, 2, size=40)
    coded = encode_hamming74(info, 70)
    # Flip one bit in the first block.
    coded[3] ^= 1
    rec = decode_hamming74(coded, 40)
    assert np.array_equal(rec, info), "Hamming failed to correct a single error"
    print("Hamming (7,4): OK")


def test_array_boresight() -> None:
    g = ula_power_gain(0.3, 0.3, n_elements=8)
    assert abs(g - 1.0) < 1e-9, g
    g_off = ula_power_gain(0.3, 0.0, n_elements=8)
    assert g_off < 1.0, g_off
    print(f"ULA array factor: boresight={g:.3f} off-boresight={g_off:.3f} OK")


def test_si_and_fec_trial() -> None:
    cfg = SimConfig(n_monte_carlo=1, use_hamming_fec=True, si_cancellation_db=40.0)
    rng = np.random.default_rng(1)
    mse = otfs_roundtrip_mse(replace(cfg, use_hamming_fec=False), rng)
    print(f"OTFS round-trip MSE: {mse:.3e}")
    mod = OTFSModulator(cfg)
    dem = OTFSDemodulator(cfg)
    ch = HighMobilityChannel(cfg)
    rec, tx, _ = run_single_trial(mod, dem, ch, 20.0, rng, config=cfg)
    assert tx.bits.size == n_info_bits(mod.n_data_bits)
    print(
        f"Coded trial: n_info={tx.bits.size} BER={rec.ber:.4f} "
        f"radar SNR={rec.radar_snr_db:.1f} dB OK"
    )


def test_mat_loader() -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    path = find_deepsense_mat(36, root)
    assert path is not None, "scenario36.mat missing from repo"
    kin = get_deepsense_kinematics(path)
    assert kin.ranges_m.size > 100
    assert kin.rx_power_lin is not None
    print(f"MAT loader: {kin.ranges_m.size} frames, pwr median={np.median(kin.rx_power_lin):.4g} OK")


if __name__ == "__main__":
    test_hamming()
    test_array_boresight()
    test_si_and_fec_trial()
    test_mat_loader()
    print("All review-fix smoke tests passed.")
