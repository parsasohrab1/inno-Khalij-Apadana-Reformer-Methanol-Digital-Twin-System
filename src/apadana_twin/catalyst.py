"""Methanol catalyst activity trend and time to the replacement threshold, with a residual-based prediction interval."""
import numpy as np

R = 8.314462618


def arrhenius_rate(k0, ea_j_mol, temp_c):
    """Sintering-type rate constant k = k0 * exp(-Ea / (R T))."""
    return k0 * np.exp(-ea_j_mol / (R * (np.asarray(temp_c, float) + 273.15)))


def fit_trend(t_h, activity):
    """Linear activity trend a(t) = a0 - s*t by least squares; returns (a0, s, residual_sd)."""
    t = np.asarray(t_h, float); a = np.asarray(activity, float)
    slope, a0 = np.polyfit(t, a, 1)
    res = a - (a0 + slope * t)
    return float(a0), float(-slope), float(res.std(ddof=2))


def hours_to_threshold(t_h, activity, threshold=65.0, z=1.645):
    """Estimated time (from the last sample) when activity reaches `threshold`, with a rough one-sided band.

    Returns (estimate_h, early_h, late_h) or None when the trend is not decreasing."""
    a0, s, sd = fit_trend(t_h, activity)
    n = len(t_h); span = float(np.ptp(t_h)) or 1.0
    s_se = sd / (span * np.sqrt(n / 12.0))                        # standard error of a regression slope on uniform spacing
    if s <= 1e-9 * max(abs(a0), 1.0) or s <= z * s_se:             # flat, increasing or statistically insignificant decline
        return None
    t_last = float(np.asarray(t_h, float)[-1])
    est = (a0 - threshold) / s - t_last
    early = (a0 - threshold) / (s + z * s_se) - t_last
    late = (a0 - threshold) / max(s - z * s_se, 1e-12) - t_last
    return max(est, 0.0), max(early, 0.0), max(late, 0.0)
