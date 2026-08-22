"""Optional Hamming (7,4) FEC for coded-BER ablations.

The main Monte Carlo campaign stays uncoded (``SimConfig.use_hamming_fec=False``)
so Table 2 / Figure 2 remain comparable.  When the flag is on, information
bits are encoded before 16-QAM mapping and decoded after demapping.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

IntArray = NDArray[np.int_]


def n_info_bits(n_channel_bits: int) -> int:
    """Largest information length that fits in ``n_channel_bits`` Hamming blocks."""
    return (int(n_channel_bits) // 7) * 4


def _encode_block(d: np.ndarray) -> np.ndarray:
    """Even-parity Hamming(7,4): [p1, p2, d0, p4, d1, d2, d3]."""
    p1 = d[0] ^ d[1] ^ d[3]
    p2 = d[0] ^ d[2] ^ d[3]
    p4 = d[1] ^ d[2] ^ d[3]
    return np.array([p1, p2, d[0], p4, d[1], d[2], d[3]], dtype=np.int_)


def encode_hamming74(info_bits: IntArray, n_channel_bits: int) -> IntArray:
    """Encode info bits; pad unused channel bits with zeros."""
    info = np.asarray(info_bits, dtype=np.int_).ravel() % 2
    n_blocks = n_channel_bits // 7
    need = n_blocks * 4
    if info.size < need:
        info = np.concatenate([info, np.zeros(need - info.size, dtype=np.int_)])
    info = info[:need]
    coded = np.empty((n_blocks, 7), dtype=np.int_)
    blocks = info.reshape(n_blocks, 4)
    for i in range(n_blocks):
        coded[i] = _encode_block(blocks[i])
    payload = coded.reshape(-1)
    if payload.size < n_channel_bits:
        payload = np.concatenate(
            [payload, np.zeros(n_channel_bits - payload.size, dtype=np.int_)]
        )
    return payload.astype(np.int_)


def decode_hamming74(channel_bits: IntArray, n_info: int) -> IntArray:
    """Single-error-correcting Hamming decoder; return ``n_info`` information bits."""
    rx = np.asarray(channel_bits, dtype=np.int_).ravel() % 2
    n_blocks = rx.size // 7
    rx = rx[: n_blocks * 7].reshape(n_blocks, 7).copy()
    info_out = np.empty(n_blocks * 4, dtype=np.int_)
    for i in range(n_blocks):
        c = rx[i]
        s1 = c[0] ^ c[2] ^ c[4] ^ c[6]
        s2 = c[1] ^ c[2] ^ c[5] ^ c[6]
        s4 = c[3] ^ c[4] ^ c[5] ^ c[6]
        pos = int(s1 + 2 * s2 + 4 * s4)
        if 1 <= pos <= 7:
            c[pos - 1] ^= 1
        info_out[4 * i : 4 * i + 4] = (c[2], c[4], c[5], c[6])
    if info_out.size < n_info:
        info_out = np.concatenate(
            [info_out, np.zeros(n_info - info_out.size, dtype=np.int_)]
        )
    return info_out[:n_info].astype(np.int_)
