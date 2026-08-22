"""Radar parameter estimation and communication MMSE equalization on the DD grid.

Radar
-----
Under rectangular-pulse OTFS the Delay-Doppler input-output relation is a
2-D circular convolution with a sparse spreading function h[ℓ, k].  A
high-energy impulse pilot at (ℓ_p, k_p) therefore images h around the
received coordinates (ℓ_p + ℓ_τ, k_p + k_ν).  Matched filtering with the
known pilot, 2-D peak search, and separable parabolic interpolation yield
fractional delay / Doppler indices which convert to

    R = c τ / 2 ,     v = c ν / (2 f_c) .

Communication
-------------
The same pilot image is used as a sparse DD-domain channel estimate.
The reconstructed pilot echo h ⊛ x_pilot is subtracted (SIC) so the
Wiener filter sees a zero-mean data grid.  Equalization is then
    X̂ = IFFT2{ H* Y_data  /  (|H|² + σ²/σ_x² + λ |H|²) }
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from scipy.fft import fft2, ifft2

from src.channel import two_way_range_m, two_way_velocity_mps
from src.config import SPEED_OF_LIGHT, SimConfig
from src.otfs_modem import bits_to_qam16, qam16_to_bits

ComplexArray = NDArray[np.complex128]
RealArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]
IntArray = NDArray[np.int_]


def _wrap_half(index: float, size: int) -> float:
    """Wrap a (possibly fractional) index into ``(-size/2, size/2]``."""
    return float((index + size / 2.0) % size - size / 2.0)


def _parabolic_offset(left: float, center: float, right: float) -> float:
    """Sub-bin offset from a 3-point parabolic fit to a discrete peak.

    The interpolator is applied to |·|^2 samples.  The returned offset is
    clipped to [-0.5, 0.5] to reject pathological noise-only denominators.
    """
    denom = left - 2.0 * center + right
    if abs(denom) < 1e-18:
        return 0.0
    offset = 0.5 * (left - right) / denom
    return float(np.clip(offset, -0.5, 0.5))


def _quadratic_peak_offset(
    mag2: RealArray, ell0: int, k0: int
) -> tuple[float, float]:
    """Sub-bin (Δℓ, Δk) from a 3x3 least-squares quadratic surface fit."""
    m, n = mag2.shape
    xs: list[float] = []
    ys: list[float] = []
    zs: list[float] = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            xs.append(float(dx))
            ys.append(float(dy))
            zs.append(float(mag2[(ell0 + dx) % m, (k0 + dy) % n]))
    x = np.asarray(xs)
    y = np.asarray(ys)
    design = np.column_stack([np.ones(9), x, y, x**2, y**2, x * y])
    coef, *_ = np.linalg.lstsq(design, np.asarray(zs), rcond=None)
    _a, b, c, d, e, f = coef
    hess = np.array([[2.0 * d, f], [f, 2.0 * e]], dtype=np.float64)
    try:
        delta = np.linalg.solve(hess, np.array([-b, -c], dtype=np.float64))
    except np.linalg.LinAlgError:
        return 0.0, 0.0
    return float(np.clip(delta[0], -0.75, 0.75)), float(np.clip(delta[1], -0.75, 0.75))


def matched_filter_dd(
    y_dd: ComplexArray,
    pilot_loc: tuple[int, int],
    pilot_value: complex,
) -> ComplexArray:
    """Circular 2-D matched filter of the received DD grid against the known pilot.

    For an impulse pilot of amplitude P at (ℓ_p, k_p) this is a conjugated
    circular shift of Y, implemented via the convolution theorem:

        MF = IFFT2{ FFT2(Y) · conj(FFT2(template)) }
    """
    template = np.zeros_like(y_dd)
    ell_p, k_p = pilot_loc
    template[ell_p, k_p] = pilot_value
    y_f = fft2(y_dd)
    t_f = fft2(template)
    mf = ifft2(y_f * np.conjugate(t_f))
    energy = float(np.abs(pilot_value) ** 2)
    if energy > 0.0:
        mf = mf / energy
    return mf.astype(np.complex128, copy=False)


def estimate_dd_channel(
    y_dd: ComplexArray,
    pilot_loc: tuple[int, int],
    pilot_value: complex,
    delay_span: int,
    doppler_span: int,
    *,
    relative_threshold: float = 0.02,
) -> ComplexArray:
    """Least-squares DD spreading-function estimate from the protected pilot region.

    Because X is zero in a guard larger than the channel support, the received
    bins around the transmit pilot satisfy  Y[ℓ_p + ℓ, k_p + k] ≈ P · h[ℓ, k]
    for the *physical* support ℓ ∈ {0..L}, k ∈ {-K..K}.  Values outside that
    support are left at zero so Doppler-shifted data at the guard edge cannot
    pollute the CSI.      Taps more than ``relative_threshold`` below the peak
    (linear) are also zeroed.  Default 0.02 keeps weak TDL-D
    clutter that a 0.05 cutoff was discarding (that cutoff was
    the main BER-floor contributor).
    """
    m, n = y_dd.shape
    ell_p, k_p = pilot_loc
    h_est = np.zeros((m, n), dtype=np.complex128)
    if abs(pilot_value) < 1e-18:
        return h_est

    ell_off = np.arange(0, delay_span + 1, dtype=np.int_)
    k_off_signed = np.arange(-doppler_span, doppler_span + 1, dtype=np.int_)
    ell_rx = (ell_p + ell_off) % m
    k_rx = (k_p + k_off_signed) % n
    window = y_dd[np.ix_(ell_rx, k_rx)] / pilot_value
    h_est[np.ix_(ell_off % m, k_off_signed % n)] = window

    peak = float(np.max(np.abs(h_est)))
    if peak > 0.0 and relative_threshold > 0.0:
        h_est[np.abs(h_est) < relative_threshold * peak] = 0.0
    return h_est


def find_interpolated_peak(
    z: ComplexArray,
    search_ell: NDArray[np.int_],
    search_k: NDArray[np.int_],
) -> tuple[float, float, float]:
    """Argmax of |z|^2 over a (wrapped) search window, with parabolic refinement.

    Returns
    -------
    ell_hat, k_hat, peak_mag
        Fractional peak coordinates in the *global* DD index system, and the
        interpolated |z| magnitude at the discrete argmax.
    """
    m, n = z.shape
    mag2_full = np.abs(z) ** 2
    mag2 = mag2_full[np.ix_(search_ell, search_k)]
    loc = np.unravel_index(int(np.argmax(mag2)), mag2.shape)
    i_loc, j_loc = int(loc[0]), int(loc[1])
    ell0 = int(search_ell[i_loc])
    k0 = int(search_k[j_loc])

    left_e = mag2_full[(ell0 - 1) % m, k0]
    mid_e = mag2_full[ell0, k0]
    right_e = mag2_full[(ell0 + 1) % m, k0]
    left_k = mag2_full[ell0, (k0 - 1) % n]
    right_k = mag2_full[ell0, (k0 + 1) % n]

    ell_hat = ell0 + _parabolic_offset(left_e, mid_e, right_e)
    k_hat = k0 + _parabolic_offset(left_k, mid_e, right_k)
    d_ell, d_k = _quadratic_peak_offset(mag2_full, ell0, k0)
    if np.isfinite(d_ell) and np.isfinite(d_k):
        ell_hat = ell0 + d_ell
        k_hat = k0 + d_k
    return float(ell_hat), float(k_hat), float(np.sqrt(mid_e))


@dataclass
class RadarEstimate:
    """Physical radar output extracted from one received OTFS frame."""

    range_m: float
    velocity_mps: float
    delay_s: float
    doppler_hz: float
    delay_bins: float
    doppler_bins: float
    peak_magnitude: float


def estimate_radar_parameters(
    rx_dd_grid: ComplexArray,
    tx_pilot_loc: tuple[int, int],
    *,
    config: SimConfig,
    pilot_value: complex | None = None,
    doppler_offset_hz: float = 0.0,
) -> RadarEstimate:
    """Estimate two-way range (m) and relative velocity (m/s) from the DD grid.

    Parameters
    ----------
    rx_dd_grid:
        Received Delay-Doppler matrix Y of shape ``(M, N)``.
    tx_pilot_loc:
        Transmit pilot coordinates ``(ℓ_p, k_p)``.
    config:
        Simulation configuration (resolutions, guards, carrier).
    pilot_value:
        Known complex pilot amplitude.  Defaults to ``config.pilot_amplitude``.
    doppler_offset_hz:
        Known Doppler pre-rotation that was applied before the radar
        receiver, added back *before* converting the residual peak to
        velocity.  Leave at ``0.0`` for the reactive baseline
        (:func:`src.simulation.run_single_trial`).

        Shared one-way ramp (:meth:`HighMobilityChannel.apply_with_precomp`):
        the radar self-echo carries two-way kinematics while the transmitter
        only pre-rotates by the one-way predicted Doppler ``f̂_D``, so the
        measured residual is (report Eq. 19)

            ν_meas = 2 f_D − f̂_D

        rather than the true two-way Doppler ``2 f_D``.  Pass
        ``doppler_offset_hz = f̂_D`` so that

            ν_meas + f̂_D = (2 f_D − f̂_D) + f̂_D = 2 f_D.

        Split branch-matched ramps
        (:meth:`HighMobilityChannel.apply_with_split_precomp`): the radar
        branch is pre-rotated by the full two-way ``2 f̂_D``, so the residual
        is ``2 f_D − 2 f̂_D``.  Pass ``doppler_offset_hz = 2 f̂_D`` or a
        perfect forecast silently zeros the radar's velocity sensitivity.
    """
    if pilot_value is None:
        pilot_value = complex(config.pilot_amplitude, 0.0)

    mf = matched_filter_dd(rx_dd_grid, tx_pilot_loc, pilot_value)
    # Impulse-pilot matched filter peaks at the delay–Doppler *offset*
    # (ℓ_τ, k_ν) near the origin.  Search the TWO-WAY radar support, not
    # the one-way communication CSI window.
    ell_axis = np.arange(0, config.radar_delay_span + 1, dtype=np.int_)
    k_axis = (np.arange(-config.radar_doppler_span, config.radar_doppler_span + 1) % config.N).astype(
        np.int_
    )
    delay_bins, doppler_bins, peak_mag = find_interpolated_peak(mf, ell_axis, k_axis)
    delay_bins = _wrap_half(delay_bins, config.M)
    doppler_bins = _wrap_half(doppler_bins, config.N)
    delay_s = delay_bins * config.delay_resolution_s
    doppler_hz = doppler_bins * config.doppler_resolution_hz + float(doppler_offset_hz)
    return RadarEstimate(
        range_m=two_way_range_m(delay_s),
        velocity_mps=two_way_velocity_mps(doppler_hz, config.carrier_freq_hz),
        delay_s=delay_s,
        doppler_hz=doppler_hz,
        delay_bins=delay_bins,
        doppler_bins=doppler_bins,
        peak_magnitude=peak_mag,
    )


def cancel_pilot_echo(
    y_dd: ComplexArray,
    h_est: ComplexArray,
    pilot_loc: tuple[int, int],
    pilot_value: complex,
) -> ComplexArray:
    """Subtract the reconstructed pilot echo ``h_est ⊛ x_pilot`` from Y.

    The 2-D circular convolution is evaluated with the convolution theorem
    so that the subsequent MMSE equalizer sees an approximately zero-mean
    data-only grid (the boosted radar impulse is removed).
    """
    x_pilot = np.zeros_like(y_dd)
    ell_p, k_p = pilot_loc
    x_pilot[ell_p, k_p] = pilot_value
    y_pilot = ifft2(fft2(h_est) * fft2(x_pilot))
    return (y_dd - y_pilot).astype(np.complex128, copy=False)


def mmse_equalize_2d(
    y_dd: ComplexArray,
    h_est: ComplexArray,
    noise_var: float,
    signal_var: float = 1.0,
    ridge: float = 0.10,
) -> ComplexArray:
    """Localized 2-D MMSE (Wiener) deconvolution of Y = h ⊛ X + W.

    ``H`` is the unnormalized 2-D DFT of the sparse DD spreading estimate.
    The ridge is scaled by mean(|H|^2) so the regularizer is invariant to
    absolute path-loss (physical-watt) amplitude.
    """
    h_f = fft2(h_est)
    y_f = fft2(y_dd)
    h_pow = float(np.mean(np.abs(h_f) ** 2))
    nsr = noise_var / max(signal_var, 1e-18) + max(ridge, 0.0) * max(h_pow, 1e-30)
    x_hat = ifft2(np.conjugate(h_f) / (np.abs(h_f) ** 2 + nsr) * y_f)
    return np.asarray(x_hat, dtype=np.complex128)


def iterative_dd_equalize(
    y_dd: ComplexArray,
    h_est: ComplexArray,
    data_mask: BoolArray,
    noise_var: float,
    config: SimConfig,
    n_iterations: int | None = None,
    signal_var: float = 1.0,
    ridge: float | None = None,
    pilot_loc: tuple[int, int] | None = None,
    pilot_value: complex | None = None,
) -> ComplexArray:
    """Residual-MMSE interference cancellation in the Delay-Doppler domain.

    A cheap turbo-style approximation to message passing:

    1. SIC the known pilot echo (same as the linear equalizer).
    2. Initial 2-D Wiener estimate.
    3. Damped parallel IC: reconstruct ``h ⊛ X_sliced``, cancel a
       fraction ``μ=0.15`` of it, re-equalize, and add the cancelled
       component back.  Full hard-decision IC diverges at ``f_d T ≈ 0.1``.
    4. Shrink the ridge by 0.7 each round, floored at 0.05.
    5. Keep the iterate with the lowest reconstruction residual so the
       loop cannot finish worse than the linear MMSE start.
    """
    n_iter = int(config.equalizer_iterations if n_iterations is None else n_iterations)
    ridge_use = float(config.mmse_ridge if ridge is None else ridge)
    y_eq = y_dd
    if pilot_loc is not None and pilot_value is not None:
        y_eq = cancel_pilot_echo(y_dd, h_est, pilot_loc, pilot_value)

    x_hat = mmse_equalize_2d(
        y_eq, h_est, noise_var, signal_var=signal_var, ridge=ridge_use
    )
    best = x_hat
    mu = 0.15  # partial parallel IC; full cancellation diverges at this Doppler

    def _recon_energy(x_grid: ComplexArray) -> float:
        sliced = np.zeros_like(x_grid)
        sliced[data_mask] = bits_to_qam16(qam16_to_bits(x_grid[data_mask]))
        y_recon = ifft2(fft2(h_est) * fft2(sliced))
        return float(np.mean(np.abs(y_eq - y_recon) ** 2))

    best_e = _recon_energy(x_hat)
    for _ in range(max(n_iter, 0)):
        sliced = np.zeros_like(x_hat)
        sliced[data_mask] = bits_to_qam16(qam16_to_bits(x_hat[data_mask]))
        y_recon = ifft2(fft2(h_est) * fft2(sliced))
        energy = float(np.mean(np.abs(y_eq - y_recon) ** 2))
        if energy < best_e:
            best = x_hat
            best_e = energy
        y_pic = (y_eq - mu * y_recon).astype(np.complex128, copy=False)
        ridge_use = max(ridge_use * 0.7, 0.05)
        x_pic = mmse_equalize_2d(
            y_pic, h_est, noise_var, signal_var=signal_var, ridge=ridge_use
        )
        updated = x_hat.copy()
        updated[data_mask] = x_pic[data_mask] + mu * sliced[data_mask]
        x_hat = updated
    if _recon_energy(x_hat) < best_e:
        best = x_hat
    return np.asarray(best, dtype=np.complex128)


def equalize_and_demodulate(
    rx_dd_grid: ComplexArray,
    h_est: ComplexArray,
    data_mask: BoolArray,
    noise_var: float,
    *,
    config: SimConfig,
    signal_var: float = 1.0,
    rx_tf_grid: ComplexArray | None = None,
    pilot_loc: tuple[int, int] | None = None,
    pilot_value: complex | None = None,
    ridge: float | None = None,
) -> tuple[IntArray, ComplexArray]:
    """Cancel the known pilot echo, then 2-D MMSE-equalize and demap 16-QAM.

    Branches on ``config.use_iterative_equalizer``.  ``ridge`` overrides
    ``config.mmse_ridge`` (used by the adaptive-ridge selector).
    """
    del rx_tf_grid  # equalization is performed in the DD domain
    ridge_use = float(config.mmse_ridge if ridge is None else ridge)
    if config.use_iterative_equalizer:
        x_hat = iterative_dd_equalize(
            rx_dd_grid,
            h_est,
            data_mask,
            noise_var,
            config,
            n_iterations=config.equalizer_iterations,
            signal_var=signal_var,
            ridge=ridge_use,
            pilot_loc=pilot_loc,
            pilot_value=pilot_value,
        )
    else:
        y_eq = rx_dd_grid
        if pilot_loc is not None and pilot_value is not None:
            y_eq = cancel_pilot_echo(rx_dd_grid, h_est, pilot_loc, pilot_value)
        x_hat = mmse_equalize_2d(
            y_eq,
            h_est,
            noise_var,
            signal_var=signal_var,
            ridge=ridge_use,
        )
    bits_hat = qam16_to_bits(x_hat[data_mask])
    return bits_hat, x_hat


def crlb_range_velocity(
    config: SimConfig,
    snr_linear: float,
) -> tuple[float, float]:
    """Cramér-Rao lower bound on range (m) and velocity (m/s) RMSE.

    Single-tone delay / Doppler CRLB (Kay, *Fundamentals of Statistical
    Signal Processing, Vol. I*, Ch. 3), adapted to the OTFS occupied
    bandwidth ``B`` and frame duration ``T``:

        CRLB(delay)   = 6 / ((2π)² SNR B² N)     [s²]
        CRLB(Doppler) = 6 / ((2π)² SNR T² N)     [Hz²]

    Converted to two-way range / velocity with ``R = c τ / 2`` and
    ``v = c ν / (2 f_c)``.  ``snr_linear`` must be the *radar* SNR.
    Returns the square-root bounds (RMSE units) for overlay on Figure 3.
    """
    snr = max(float(snr_linear), 1e-18)
    two_pi_sq = (2.0 * np.pi) ** 2
    n_sym = float(config.N)
    bandwidth = float(config.bandwidth_hz)
    frame_t = float(config.frame_duration_s)
    crlb_delay_s2 = 6.0 / (two_pi_sq * snr * bandwidth ** 2 * n_sym)
    crlb_doppler_hz2 = 6.0 / (two_pi_sq * snr * frame_t ** 2 * n_sym)
    crlb_range_m = (SPEED_OF_LIGHT / 2.0) * np.sqrt(crlb_delay_s2)
    crlb_vel_mps = (
        SPEED_OF_LIGHT / (2.0 * config.carrier_freq_hz)
    ) * np.sqrt(crlb_doppler_hz2)
    return float(crlb_range_m), float(crlb_vel_mps)
