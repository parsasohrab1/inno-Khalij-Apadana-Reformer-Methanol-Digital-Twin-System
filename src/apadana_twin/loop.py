"""Joint syngas module-ratio recommendation under tube and catalyst health constraints."""
from dataclasses import dataclass

import numpy as np

from apadana_twin import alerts, syngas


@dataclass(frozen=True)
class PlantState:
    module_ratio: float
    tube_remaining_h: float
    catalyst_remaining_h: float | None


@dataclass(frozen=True)
class LoopRecommendation:
    module_ratio: float
    in_band: bool
    tube_level: str
    catalyst_level: str
    rationale: str


def recommend(
    state: PlantState,
    *,
    band=(2.0, 2.1),
    tube_critical_h: float = 48.0,
    tube_warning_h: float = 72.0,
    catalyst_critical_h: float = 90 * 24.0,
    catalyst_warning_h: float = 180 * 24.0,
    step: float = 0.02,
) -> LoopRecommendation:
    """Pick a module ratio inside the band that eases the tighter asset constraint."""
    low, high = band
    m0 = float(np.clip(state.module_ratio, low, high))
    tube = alerts.tube_alert(state.tube_remaining_h, critical_h=tube_critical_h, warning_h=tube_warning_h)
    cat = alerts.catalyst_alert(
        state.catalyst_remaining_h,
        critical_h=catalyst_critical_h,
        warning_h=catalyst_warning_h,
    )

    target = m0
    if tube.level == "critical" or cat.level == "critical":
        target = low
        why = "critical asset horizon; bias to conservative module ratio"
    elif tube.level == "warning" or cat.level == "warning":
        target = min(m0, (low + high) / 2.0)
        why = "warning horizon; partial de-tune of module ratio"
    else:
        why = "both assets outside warning; hold current setpoint"

    # Discrete steps keep the recommendation explainable to operators.
    steps = np.arange(low, high + step / 2, step)
    best = float(steps[np.argmin(np.abs(steps - target))])
    return LoopRecommendation(
        module_ratio=best,
        in_band=bool(syngas.in_band(best, low, high)),
        tube_level=tube.level,
        catalyst_level=cat.level,
        rationale=why,
    )