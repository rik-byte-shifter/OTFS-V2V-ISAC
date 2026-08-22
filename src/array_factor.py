"""Analog ULA array factor for GPS-steered mmWave beams.

``SimConfig.tx_gain_dbi`` / ``rx_gain_dbi`` remain the *element* (or
boresight) gains.  This module supplies the additional power multiplier
``|AF(θ)|^2`` when the array is steered to a predicted azimuth.
"""

from __future__ import annotations

import numpy as np


def ula_power_gain(
    theta_true_rad: float,
    theta_steer_rad: float,
    n_elements: int = 8,
    d_over_lambda: float = 0.5,
) -> float:
    """Two-way-ready *one-way* ULA power gain relative to boresight.

    Returns 1 when the steer angle matches the true azimuth (or when
    ``n_elements < 2``).  Both the communication and radar links should
    multiply their power gains by this factor once per end, i.e. typically
    ``gain_tx * gain_rx``.
    """
    n = max(int(n_elements), 1)
    if n < 2:
        return 1.0
    psi = (
        2.0
        * np.pi
        * float(d_over_lambda)
        * (np.sin(float(theta_true_rad)) - np.sin(float(theta_steer_rad)))
    )
    half = 0.5 * psi
    if abs(np.sin(half)) < 1e-12:
        af = 1.0
    else:
        af = float(np.sin(n * half) / (n * np.sin(half)))
    return float(abs(af) ** 2)
