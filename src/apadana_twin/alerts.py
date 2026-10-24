"""Tiered alerts for tube rupture risk and catalyst replacement."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Alert:
    level: str          # info | warning | critical
    message: str


def tube_alert(remaining_h, critical_h=720.0, warning_h=4320.0):
    if remaining_h <= critical_h:
        return Alert("critical", f"tube remaining life {remaining_h:.0f} h <= {critical_h:.0f} h")
    if remaining_h <= warning_h:
        return Alert("warning", f"tube remaining life {remaining_h:.0f} h <= {warning_h:.0f} h")
    return Alert("info", "tube life within normal range")


def catalyst_alert(hours_left, critical_h=24 * 30, warning_h=24 * 90):
    if hours_left is None:
        return Alert("info", "no decreasing activity trend")
    if hours_left <= critical_h:
        return Alert("critical", f"catalyst reaches replacement threshold in {hours_left:.0f} h")
    if hours_left <= warning_h:
        return Alert("warning", f"catalyst reaches replacement threshold in {hours_left:.0f} h")
    return Alert("info", "catalyst activity within normal range")
