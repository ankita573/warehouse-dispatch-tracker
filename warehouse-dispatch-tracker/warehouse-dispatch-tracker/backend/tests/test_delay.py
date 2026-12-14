from datetime import date

import pytest

from app.services.delay_service import calculate_delay, normalize_status

TODAY = date(2026, 6, 15)


def test_pending_with_past_date_is_delayed():
    r = calculate_delay("Pending", date(2026, 6, 10), today=TODAY)
    assert r["delay_status"] == "DELAYED"
    assert r["is_delayed"] is True
    assert r["days_delayed"] == 5


def test_pending_one_day_late_uses_singular():
    r = calculate_delay("Pending", date(2026, 6, 14), today=TODAY)
    assert r["delay_message"] == "Delayed by 1 day"


def test_pending_with_today_date_is_pending():
    r = calculate_delay("Pending", TODAY, today=TODAY)
    assert r["delay_status"] == "PENDING"
    assert r["is_delayed"] is False
    assert r["delay_message"] == "Due today"


def test_pending_with_future_date_is_pending():
    r = calculate_delay("Pending", date(2026, 6, 18), today=TODAY)
    assert r["delay_status"] == "PENDING"
    assert r["is_delayed"] is False
    assert r["delay_message"] == "Due in 3 days"


def test_dispatched_is_never_delayed_even_if_date_passed():
    r = calculate_delay("Dispatched", date(2020, 1, 1), today=TODAY)
    assert r["delay_status"] == "NOT DELAYED"
    assert r["is_delayed"] is False


def test_delivered_is_completed():
    r = calculate_delay("Delivered", date(2020, 1, 1), today=TODAY)
    assert r["delay_status"] == "COMPLETED"
    assert r["is_delayed"] is False


def test_delay_changes_automatically_when_date_moves():
    due = date(2026, 6, 15)
    assert calculate_delay("Pending", due, today=date(2026, 6, 15))["is_delayed"] is False
    assert calculate_delay("Pending", due, today=date(2026, 6, 16))["is_delayed"] is True


@pytest.mark.parametrize("raw,expected", [
    ("pending", "Pending"), (" Dispatched ", "Dispatched"),
    ("DELIVERED", "Delivered"), ("Lost", None), ("", None), (None, None),
])
def test_normalize_status(raw, expected):
    assert normalize_status(raw) == expected
