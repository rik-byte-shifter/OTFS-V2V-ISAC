"""Conventional CP-OFDM communications baseline (no ICI cancellation).

Same M, N, CP, Gray 16-QAM, TDL-D communication link, P_tx, and thermal
noise as the OTFS chain.  Data live on the time-frequency grid directly
(no ISFFT / SFFT).  Comb-type pilots occupy every 4th subcarrier so the
reserved-bin count (~M/4 * N = 4096) matches the OTFS guard region
(~3969 bins).  The receiver is a per-subcarrier one-tap MMSE equalizer
with linear frequency-domain interpolation — deliberately *without* ICI
cancellation, so residual Doppler leakage is the intended impairment.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.config import SimConfig
from src.otfs_modem import (
    ComplexArray,
    BoolArray,
    IntArray,
    bits_to_qam16,
    heisenberg,
    qam16_to_bits,
    wigner,
)

# Comb stride chosen so M/4 * N ≈ OTFS pilot+guard occupancy.
COMB_STRIDE: int = 4


@dataclass
class OFDMTransmitFrame:
    """One CP-OFDM frame plus the bookkeeping needed at the receiver."""

    bits: IntArray
    tf_grid: ComplexArray
    time_signal: ComplexArray
    data_mask: BoolArray
    pilot_mask: BoolArray
    pilot_subcarriers: NDArray[np.int_]
    n_data_symbols: int


class OFDMModulator:
    """Map 16-QAM onto a TF grid with a comb pilot pattern and emit CP-OFDM."""

    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
        self.pilot_subcarriers = np.arange(0, config.M, COMB_STRIDE, dtype=np.int_)
        self.pilot_mask, self.data_mask = self._build_masks()

    def _build_masks(self) -> tuple[BoolArray, BoolArray]:
        cfg = self.cfg
        pilot_mask = np.zeros((cfg.M, cfg.N), dtype=bool)
        pilot_mask[self.pilot_subcarriers, :] = True
        data_mask = ~pilot_mask
        return pilot_mask, data_mask

    @property
    def n_data_symbols(self) -> int:
        return int(np.count_nonzero(self.data_mask))

    @property
    def n_data_bits(self) -> int:
        return self.n_data_symbols * self.cfg.bits_per_symbol

    def modulate(self, rng: np.random.Generator) -> OFDMTransmitFrame:
        cfg = self.cfg
        bits = rng.integers(0, 2, size=self.n_data_bits, dtype=np.int_)
        data_symbols = bits_to_qam16(bits)
        tf_grid = np.zeros((cfg.M, cfg.N), dtype=np.complex128)
        tf_grid[self.data_mask] = data_symbols
        # Unit-amplitude comb pilots (same average energy as 16-QAM).
        tf_grid[self.pilot_mask] = 1.0 + 0.0j
        time_signal = heisenberg(tf_grid, cfg.cp_len)
        return OFDMTransmitFrame(
            bits=bits,
            tf_grid=tf_grid,
            time_signal=time_signal,
            data_mask=self.data_mask,
            pilot_mask=self.pilot_mask,
            pilot_subcarriers=self.pilot_subcarriers,
            n_data_symbols=self.n_data_symbols,
        )


class OFDMDemodulator:
    def __init__(self, config: SimConfig) -> None:
        self.cfg = config

    def demodulate(self, r: ComplexArray) -> ComplexArray:
        cfg = self.cfg
        return wigner(r, cfg.M, cfg.N, cfg.cp_len)


def equalize_ofdm(
    y_tf: ComplexArray,
    tx: OFDMTransmitFrame,
    noise_var: float,
    ridge: float = 0.05,
) -> IntArray:
    """Per-subcarrier one-tap MMSE with linear interpolation of comb CSI.

    No ICI cancellation: each OFDM symbol is equalized independently.
    """
    m, n = y_tf.shape
    sc_idx = np.arange(m, dtype=np.float64)
    pilots = tx.pilot_subcarriers.astype(np.float64)
    x_hat = np.zeros_like(y_tf)
    nsr = float(noise_var) + max(ridge, 0.0)

    for slot in range(n):
        y_p = y_tf[tx.pilot_subcarriers, slot]
        h_p = y_p  # known pilot = 1
        # Unwrap circular-ish interpolation along frequency: linear in bin index.
        real_i = np.interp(sc_idx, pilots, np.real(h_p))
        imag_i = np.interp(sc_idx, pilots, np.imag(h_p))
        h = real_i + 1j * imag_i
        denom = np.abs(h) ** 2 + nsr
        x_hat[:, slot] = np.conjugate(h) / denom * y_tf[:, slot]

    return qam16_to_bits(x_hat[tx.data_mask])
