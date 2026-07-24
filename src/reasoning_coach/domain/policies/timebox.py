from datetime import datetime, timedelta
from enum import StrEnum


class TimeboxDecision(StrEnum):
    CONTINUE = "continue"
    WRAP_UP = "wrap_up"
    STOP = "stop"


def decide_timebox(started_at: datetime, now: datetime) -> TimeboxDecision:
    if started_at.tzinfo is None or now.tzinfo is None:
        raise ValueError("timebox timestamps must be timezone-aware")
    elapsed = now - started_at
    if elapsed < timedelta(0):
        raise ValueError("now cannot precede started_at")
    if elapsed >= timedelta(minutes=20):
        return TimeboxDecision.STOP
    if elapsed >= timedelta(minutes=18):
        return TimeboxDecision.WRAP_UP
    return TimeboxDecision.CONTINUE
