"""Reusable delay calculation.

Rules
-----
Pending    + dispatch date in the past  -> DELAYED
Pending    + dispatch date today/future -> PENDING
Dispatched                              -> NOT DELAYED
Delivered                               -> COMPLETED

The result is calculated on the fly. DELAYED is never saved in the database.
"""
from datetime import date
from typing import Optional

VALID_STATUSES = ("Pending", "Dispatched", "Delivered")


def get_current_date() -> date:
    """Server's current date. Single place used everywhere."""
    return date.today()


def normalize_status(status: str) -> Optional[str]:
    """Return the canonical status (e.g. 'dispatched' -> 'Dispatched') or None."""
    if not isinstance(status, str):
        return None
    cleaned = status.strip().lower()
    for valid in VALID_STATUSES:
        if valid.lower() == cleaned:
            return valid
    return None


def calculate_delay(status: str, dispatch_date: date, today: Optional[date] = None) -> dict:
    """Return delay information for one shipment."""
    today = today or get_current_date()
    canonical = normalize_status(status)

    if canonical == "Delivered":
        return _result("COMPLETED", False, 0, "Delivered - completed")

    if canonical == "Dispatched":
        return _result("NOT DELAYED", False, 0, "Dispatched - not delayed")

    if canonical == "Pending":
        days_late = (today - dispatch_date).days
        if days_late > 0:
            unit = "day" if days_late == 1 else "days"
            return _result("DELAYED", True, days_late, f"Delayed by {days_late} {unit}")
        if days_late == 0:
            return _result("PENDING", False, 0, "Due today")
        days_left = -days_late
        unit = "day" if days_left == 1 else "days"
        return _result("PENDING", False, 0, f"Due in {days_left} {unit}")

    return _result("UNKNOWN", False, 0, "Unknown status")


def _result(delay_status: str, is_delayed: bool, days_delayed: int, message: str) -> dict:
    return {
        "delay_status": delay_status,
        "is_delayed": is_delayed,
        "days_delayed": days_delayed,
        "delay_message": message,
    }
