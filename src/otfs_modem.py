"""OTFS modulator and demodulator with embedded ISAC radar pilots.

Mathematical chain (rectangular pulses, reduced-CP OTFS as OFDM in the
time-frequency domain):

    Delay-Doppler X[ℓ, k]
          -- ISFFT -->  Time-Frequency X_tf[m, n]
          -- Heisenberg / OFDM+CP -->  s[q]
          -- Wigner / CP-strip+FFT -->  Y_tf[m, n]
          -- SFFT -->  Delay-Doppler Y[ℓ, k]

Array convention throughout
---------------------------
All DD and TF matrices are shaped ``(M, N)`` =
``(delay or subcarrier, Doppler or time slot)``.

Transforms (unitary / ``norm='ortho'`` FFTs)
--------------------------------------------
Following Hadani / Raviteja, with X_dd[ℓ, k] (delay × Doppler) and
X_tf[m, n] (subcarrier × time slot),

    ISFFT:  X_tf[m, n] = 1/√(MN) Σ_{k,ℓ} X_dd[ℓ, k] exp(j 2π (n k / N − m ℓ / M))
           = IFFT_n { FFT_ℓ { X_dd } }     (FFT along delay, IFFT along Doppler)

    SFFT:   inverse of the ISFFT              (IFFT along frequency, FFT along time)

Heisenberg (rectangular pulse) is one OFDM IFFT per time slot plus a cyclic
prefix of length ``N_cp``.  With this convention the delay-axis FFT of the
ISFFT and the OFDM IFFT cancel, so the time-domain frame is an IFFT of the
DD grid along Doppler — the standard Zak-transform realization of OTFS.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.config import SimConfig
from src.fec import encode_hamming74, n_info_bits

ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]
IntArray = NDArray[np.int_]

# Gray-coded 16-QAM PAM-4 alphabets on each quadrature (unit-energy QAM
# after dividing by sqrt(10)). Bit pairs: 00, 01, 11, 10 -> -3, -1, +1, +3.
_PAM4_LEVELS: NDArray[np.float64] = np.array([-3.0, -1.0, 1.0, 3.0], dtype=np.float64)
_PAM4_GRAY_BITS: NDArray[np.int_] = np.array([[0, 0], [0, 1], [1, 1], [1, 0]], dtype=np.int_)
_QAM16_NORM: float = float(np.sqrt(10.0))


def _bits_to_pam4(bits: IntArray) -> RealArray:
    """Map Gray-coded bit pairs of shape (..., 2) onto PAM-4 levels."""
    b0 = bits[..., 0]
    b1 = bits[..., 1]
    idx = (
        (1 - b0) * b1 * 1
        + b0 * b1 * 2
        + b0 * (1 - b1) * 3
    ).astype(np.int_)
    return _PAM4_LEVELS[idx]


def bits_to_qam16(bits: IntArray) -> ComplexArray:
    """Gray-map a length-4K bit vector onto K unit-average-power 16-QAM symbols."""
    if bits.size % 4 != 0:
        raise ValueError("16-QAM mapping requires a bit length that is a multiple of 4.")
    packed = bits.reshape(-1, 4)
    i_comp = _bits_to_pam4(packed[:, 0:2])
    q_comp = _bits_to_pam4(packed[:, 2:4])
    return ((i_comp + 1j * q_comp) / _QAM16_NORM).astype(np.complex128)


def qam16_to_bits(symbols: ComplexArray) -> IntArray:
    """Hard-decision Gray demapper for unit-average-power 16-QAM."""
    i_comp = np.real(symbols) * _QAM16_NORM
    q_comp = np.imag(symbols) * _QAM16_NORM

    def _pam4_to_idx(x: RealArray) -> IntArray:
        idx = np.zeros(x.shape, dtype=np.int_)
        idx[x >= -2.0] = 1
        idx[x >= 0.0] = 2
        idx[x >= 2.0] = 3
        return idx

    i_bits = _PAM4_GRAY_BITS[_pam4_to_idx(i_comp)]
    q_bits = _PAM4_GRAY_BITS[_pam4_to_idx(q_comp)]
    return np.concatenate([i_bits, q_bits], axis=1).reshape(-1)


def isfft(x_dd: ComplexArray) -> ComplexArray:
    """Inverse symplectic finite Fourier transform: DD -> TF.

    Parameters
    ----------
    x_dd:
        Delay-Doppler grid of shape ``(M, N)``.

    Returns
    -------
    x_tf:
        Time-frequency grid of shape ``(M, N)``.
    """
    # FFT over delay (axis 0), IFFT over Doppler (axis 1).
    return np.fft.ifft(np.fft.fft(x_dd, axis=0, norm="ortho"), axis=1, norm="ortho")


def sfft(x_tf: ComplexArray) -> ComplexArray:
    """Symplectic finite Fourier transform: TF -> DD.

    Parameters
    ----------
    x_tf:
        Time-frequency grid of shape ``(M, N)``.

    Returns
    -------
    x_dd:
        Delay-Doppler grid of shape ``(M, N)``.
    """
    # IFFT over frequency (axis 0), FFT over time (axis 1).
    return np.fft.fft(np.fft.ifft(x_tf, axis=0, norm="ortho"), axis=1, norm="ortho")


def heisenberg(x_tf: ComplexArray, cp_len: int) -> ComplexArray:
    """Heisenberg transform (rectangular pulse): TF grid -> time-domain waveform.

    Each of the N columns is OFDM-modulated (unitary IFFT) and a cyclic prefix
    of ``cp_len`` samples is prepended.

    Parameters
    ----------
    x_tf:
        Time-frequency grid of shape ``(M, N)``.
    cp_len:
        Cyclic prefix length in samples.

    Returns
    -------
    s:
        Concatenated time-domain frame of length ``N * (M + cp_len)``.
    """
    m, n_slots = x_tf.shape
    time_frame = np.fft.ifft(x_tf, axis=0, norm="ortho")  # (M, N)
    if cp_len < 0:
        raise ValueError("cp_len must be non-negative.")
    if cp_len == 0:
        return np.ascontiguousarray(time_frame.reshape(m * n_slots, order="F"))

    cp = time_frame[-cp_len:, :]
    ofdm_with_cp = np.vstack([cp, time_frame])  # (M + cp_len, N)
    return np.ascontiguousarray(ofdm_with_cp.reshape((m + cp_len) * n_slots, order="F"))


def wigner(r: ComplexArray, n_delay: int, n_doppler: int, cp_len: int) -> ComplexArray:
    """Wigner transform (rectangular pulse): time-domain waveform -> TF grid.

    Parameters
    ----------
    r:
        Received time-domain frame of length ``N * (M + cp_len)``.
    n_delay, n_doppler:
        OTFS grid dimensions M, N.
    cp_len:
        Cyclic prefix length that was prepended at the transmitter.

    Returns
    -------
    y_tf:
        Time-frequency grid of shape ``(M, N)``.
    """
    samples_per_slot = n_delay + cp_len
    expected = n_doppler * samples_per_slot
    if r.size != expected:
        raise ValueError(f"Received vector length {r.size} != N*(M+CP) = {expected}.")
    frame = r.reshape((samples_per_slot, n_doppler), order="F")
    useful = frame[cp_len:, :] if cp_len > 0 else frame
    return np.fft.fft(useful, axis=0, norm="ortho")


@dataclass
class TransmitFrame:
    """One OTFS ISAC frame and the bookkeeping needed at the receiver."""

    bits: IntArray
    data_symbols: ComplexArray
    dd_grid: ComplexArray
    time_signal: ComplexArray
    data_mask: BoolArray
    pilot_mask: BoolArray
    guard_mask: BoolArray
    pilot_loc: tuple[int, int]
    pilot_value: complex


class OTFSModulator:
    """Build a Delay-Doppler ISAC grid and emit a time-domain OTFS waveform."""

    def __init__(self, config: SimConfig) -> None:
        self.cfg = config
        self.data_mask, self.pilot_mask, self.guard_mask = self._build_masks()

    def _build_masks(self) -> tuple[BoolArray, BoolArray, BoolArray]:
        """Allocate pilot, zero guard, and data regions on the M x N DD grid."""
        cfg = self.cfg
        m, n = cfg.M, cfg.N
        ell_p, k_p = cfg.pilot_loc
        gd, gk = cfg.delay_guard, cfg.doppler_guard

        delay_idx = np.arange(m)[:, None]
        doppler_idx = np.arange(n)[None, :]
        d_delay = np.minimum(np.abs(delay_idx - ell_p), m - np.abs(delay_idx - ell_p))
        d_doppler = np.minimum(np.abs(doppler_idx - k_p), n - np.abs(doppler_idx - k_p))

        pilot_mask = np.zeros((m, n), dtype=bool)
        pilot_mask[ell_p, k_p] = True
        guard_mask = (d_delay <= gd) & (d_doppler <= gk) & (~pilot_mask)
        data_mask = ~(pilot_mask | guard_mask)
        return data_mask, pilot_mask, guard_mask

    @property
    def n_data_symbols(self) -> int:
        return int(np.count_nonzero(self.data_mask))

    @property
    def n_data_bits(self) -> int:
        return self.n_data_symbols * self.cfg.bits_per_symbol

    def modulate(self, rng: np.random.Generator) -> TransmitFrame:
        """Generate a random 16-QAM OTFS frame with an embedded radar pilot.

        The DD grid is filled as

        * a high-energy impulse at ``(M/2, N/2)``,
        * a surrounding zero-power guard (to protect radar / CSI),
        * independent 16-QAM data on every remaining bin.
        """
        cfg = self.cfg
        n_channel = self.n_data_bits
        if cfg.use_hamming_fec:
            n_info = n_info_bits(n_channel)
            info = rng.integers(0, 2, size=n_info, dtype=np.int_)
            bits_on_air = encode_hamming74(info, n_channel)
            bits_for_ber = info
        else:
            bits_on_air = rng.integers(0, 2, size=n_channel, dtype=np.int_)
            bits_for_ber = bits_on_air
        data_symbols = bits_to_qam16(bits_on_air)

        m, n = cfg.M, cfg.N
        dd_grid = np.zeros((m, n), dtype=np.complex128)
        dd_grid[self.data_mask] = data_symbols
        pilot_value = complex(cfg.pilot_amplitude, 0.0)
        ell_p, k_p = cfg.pilot_loc
        dd_grid[ell_p, k_p] = pilot_value

        x_tf = isfft(dd_grid)
        s = heisenberg(x_tf, cfg.cp_len)
        return TransmitFrame(
            bits=bits_for_ber,
            data_symbols=data_symbols,
            dd_grid=dd_grid,
            time_signal=s,
            data_mask=self.data_mask,
            pilot_mask=self.pilot_mask,
            guard_mask=self.guard_mask,
            pilot_loc=cfg.pilot_loc,
            pilot_value=pilot_value,
        )


class OTFSDemodulator:
    """Recover the Delay-Doppler grid from a time-domain OTFS waveform."""

    def __init__(self, config: SimConfig) -> None:
        self.cfg = config

    def demodulate_pair(self, r: ComplexArray) -> tuple[ComplexArray, ComplexArray]:
        """Return ``(y_dd, y_tf)`` from a received time-domain frame."""
        cfg = self.cfg
        y_tf = wigner(r, cfg.M, cfg.N, cfg.cp_len)
        return sfft(y_tf), y_tf

    def demodulate(self, r: ComplexArray) -> ComplexArray:
        """Wigner transform followed by the symplectic FFT.

        Parameters
        ----------
        r:
            Received time-domain samples of one OTFS frame.

        Returns
        -------
        y_dd:
            Received Delay-Doppler grid of shape ``(M, N)``.
        """
        y_dd, _y_tf = self.demodulate_pair(r)
        return y_dd


def otfs_roundtrip_mse(config: SimConfig, rng: np.random.Generator) -> float:
    """Modulate/demodulate without a channel; return Frobenius MSE of the DD grid."""
    tx = OTFSModulator(config).modulate(rng)
    y_dd = OTFSDemodulator(config).demodulate(tx.time_signal)
    return float(np.mean(np.abs(y_dd - tx.dd_grid) ** 2))
