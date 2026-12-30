"""Public textbook reference implementation of Anis & Lloyd (1976) finite-sample
Rescaled Range (R/S) bias correction and Wilson (1927) 95% binomial score bounds.

Part of the BayesianPivot zero-IP public mathematical verification suite by Flocano Labs LLC.
Strictly implements published statistical primitives — zero proprietary execution thresholds,
entry signals, or broker routing logic.
"""

from __future__ import annotations

import math
from typing import Sequence, Tuple


def anis_lloyd_expected_rs(n: int) -> float:
    """Return the exact Anis & Lloyd (1976) expected R/S value for an i.i.d. normal series of length n."""
    if n < 2:
        raise ValueError("Window length n must be >= 2")
    if n <= 340:
        coeff = math.gamma((n - 1) / 2.0) / (math.sqrt(math.pi) * math.gamma(n / 2.0))
    else:
        coeff = 1.0 / math.sqrt(n * math.pi / 2.0)
    return coeff * sum(math.sqrt((n - r) / r) for r in range(1, n))


def empirical_rs(series: Sequence[float]) -> float:
    """Compute classical Rescaled Range (R/S) statistic on a return series."""
    n = len(series)
    if n < 2:
        raise ValueError("Series length must be >= 2")
    mean = sum(series) / n
    deviations = [x - mean for x in series]
    running = 0.0
    cum_min = 0.0
    cum_max = 0.0
    for d in deviations:
        running += d
        if running < cum_min:
            cum_min = running
        if running > cum_max:
            cum_max = running
    r_range = cum_max - cum_min
    variance = sum(d * d for d in deviations) / n
    std = math.sqrt(variance)
    return 0.0 if std == 0.0 else r_range / std


def anis_lloyd_corrected_hurst(series: Sequence[float]) -> Tuple[float, float]:
    """Return (raw_hurst, anis_lloyd_unbiased_hurst) for a finite window."""
    n = len(series)
    rs = empirical_rs(series)
    if rs <= 0.0:
        return 0.5, 0.5
    raw_h = math.log(rs) / math.log(n)
    expected_h = math.log(anis_lloyd_expected_rs(n)) / math.log(n)
    corrected_h = 0.5 + (raw_h - expected_h)
    return raw_h, corrected_h


def wilson_95_interval(wins: int, total: int, z: float = 1.959963984540054) -> Tuple[float, float, float]:
    """Return (point_estimate, lower_95, upper_95) using the Wilson binomial score interval."""
    if total <= 0:
        return 0.0, 0.0, 1.0
    p = wins / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


if __name__ == "__main__":
    p, lo, hi = wilson_95_interval(142, 250)
    print(f"Anis-Lloyd E[R/S](32) = {anis_lloyd_expected_rs(32):.6f}")
    print(f"Wilson 95% (142/250)  = {p:.4f} [{lo:.4f}, {hi:.4f}]")
