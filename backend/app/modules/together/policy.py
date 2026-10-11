"""Pure streak policy; inputs are server event times (UTC seconds)."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

TAIPEI = timezone(timedelta(hours=8))
HOUR = 3600


def taiwan_day(timestamp: int):
    return datetime.fromtimestamp(timestamp, TAIPEI).date()


def taiwan_month(timestamp: int):
    return datetime.fromtimestamp(timestamp, TAIPEI).strftime("%Y-%m")


def continuity(last: int | None, now: int):
    if last is None or now - last > 120 * HOUR:
        return "expired"
    return "active" if now - last <= 72 * HOUR else "recoverable"


@dataclass(frozen=True)
class CreditDecision:
    credited: bool
    count: int
    recovered: bool = False


def decide_credit(count, last, events, now, recover=False):
    """Non-creditable sessions never move the deadline or spend recovery uses."""
    if last is not None and now - last < 3 * HOUR:
        return CreditDecision(False, count)
    if sum(taiwan_day(event.credited_at) == taiwan_day(now) for event in events) >= 3:
        return CreditDecision(False, count)
    state = continuity(last, now)
    uses = sum(event.recovery and taiwan_month(event.credited_at) == taiwan_month(now)
               for event in events)
    recovered = state == "recoverable" and recover and uses < 2
    return CreditDecision(True, count + 1 if state == "active" or recovered else 1, recovered)
