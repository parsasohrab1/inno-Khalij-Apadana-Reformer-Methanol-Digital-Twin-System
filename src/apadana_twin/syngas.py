"""Syngas module ratio M = (H2 - CO2) / (CO + CO2) (mole basis) and a target-band check."""
import numpy as np


def module_ratio(h2, co, co2):
    h2, co, co2 = (np.asarray(x, float) for x in (h2, co, co2))
    return (h2 - co2) / (co + co2)


def in_band(m, low=2.0, high=2.1):
    """Typical methanol synthesis target band is slightly above 2; configure per plant."""
    m = np.asarray(m, float)
    return (m >= low) & (m <= high)
