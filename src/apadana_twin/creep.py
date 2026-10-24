"""Tube creep damage and remaining life: Larson-Miller type rupture-time law with Robinson's linear damage rule.

log10(t_r) = (A + B*log10(sigma)) / T_K - C     (t_r in hours, sigma in MPa, T in kelvin)
The default constants are ILLUSTRATIVE, not alloy data; `fit_rupture_law` fits them to laboratory rupture tests.
"""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class RuptureLaw:
    A: float = 30000.0
    B: float = -6000.0
    C: float = 20.0

    def rupture_hours(self, temp_c, stress_mpa):
        t_k = np.asarray(temp_c, float) + 273.15
        return 10.0 ** ((self.A + self.B * np.log10(np.asarray(stress_mpa, float))) / t_k - self.C)


def fit_rupture_law(temp_c, stress_mpa, rupture_h):
    """Least-squares fit of (A, B, C) to rupture tests: log10(t_r) * T = A + B*log10(sigma) - C*T."""
    t_k = np.asarray(temp_c, float) + 273.15
    y = np.log10(np.asarray(rupture_h, float))
    X = np.column_stack([np.ones_like(t_k) / t_k, np.log10(np.asarray(stress_mpa, float)) / t_k, -np.ones_like(t_k)])
    (a, b, c), *_ = np.linalg.lstsq(X, y, rcond=None)
    return RuptureLaw(float(a), float(b), float(c))


def damage_fraction(law, temp_c, stress_mpa, dt_h):
    """Robinson's rule: cumulative life fraction consumed, sum(dt / t_r)."""
    return float(np.sum(np.asarray(dt_h, float) / law.rupture_hours(temp_c, stress_mpa)))


def remaining_life_hours(law, damage, temp_c, stress_mpa):
    """Hours left at the current operating point; `damage` is the consumed fraction (0..1)."""
    left = max(0.0, 1.0 - damage)
    return float(left * law.rupture_hours(temp_c, stress_mpa))
