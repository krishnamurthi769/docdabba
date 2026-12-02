"""Delivery dates in Indian time."""
from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
LOCK_HOUR = 20  # the next day's count is locked at 8:00 PM
PLAN_DAYS = 7


def clock() -> dt.datetime:
    return dt.datetime.now(IST)


def today_ist(now: dt.datetime | None = None) -> dt.date:
    return (now or clock()).astimezone(IST).date()


def first_delivery_date(now: dt.datetime | None = None) -> dt.date:
    """The earliest day whose cooking count is not locked yet."""
    now = (now or clock()).astimezone(IST)
    return now.date() + dt.timedelta(days=1 if now.hour < LOCK_HOUR else 2)
