"""Stall opening hours and floors, read from docs/data/nthu-venues.json (no schema change).

Per shop, optional keys next to id/name/source:
  "floor": "2F"
  "hours": {"mon": "11:00-14:00,17:00-20:00", ..., "sat": "closed"}   (missing day = unknown)
  "closed_dates": [{"date": "2026-11-13", "part": "dinner"}]          (part: all | lunch | dinner)
  "hours_note": "In November closed every Saturday."
Times are Taiwan local time. Lunch = ranges starting before 15:00, dinner = the rest.
"""
import json
import re
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

VENUES = Path(__file__).resolve().parents[4] / "docs/data/nthu-venues.json"
TAIPEI = ZoneInfo("Asia/Taipei")
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
RANGE = re.compile(r"^([01]?\d|2[0-4]):([0-5]\d)-([01]?\d|2[0-4]):([0-5]\d)$")
PARTS = frozenset({"all", "lunch", "dinner"})
FLOOR = re.compile(r"^(B[1-3]|[1-9])F$")
DINNER_FROM = 15 * 60


def parse_day(text: str) -> list[tuple[int, int]]:
    """'11:00-14:00,17:00-20:00' -> [(660, 840), (1020, 1200)]; 'closed' -> []."""
    if text.strip().lower() == "closed":
        return []
    ranges = []
    for part in text.split(","):
        match = RANGE.match(part.strip())
        if not match:
            raise ValueError(f"Bad opening hours: {text!r}")
        h1, m1, h2, m2 = map(int, match.groups())
        start, end = h1 * 60 + m1, h2 * 60 + m2
        if not start < end <= 24 * 60:
            raise ValueError(f"Bad opening hours: {text!r}")
        ranges.append((start, end))
    return sorted(ranges)


def validate(info: dict) -> None:
    """Raise ValueError for malformed floor/hours data (used when configuring venues)."""
    if info.get("floor") is not None and not FLOOR.match(str(info["floor"])):
        raise ValueError("Floor must look like 1F, 2F or B1F")
    hours = info.get("hours") or {}
    if not isinstance(hours, dict) or not set(hours) <= set(DAYS):
        raise ValueError("Hours must be keyed by mon..sun")
    for text in hours.values():
        parse_day(text)
    for item in info.get("closed_dates") or []:
        date.fromisoformat(item["date"])
        if item.get("part", "all") not in PARTS:
            raise ValueError("Closed part must be all, lunch or dinner")


def ranges_on(info: dict, day: date) -> list[tuple[int, int]] | None:
    """Opening ranges for that date, or None when the stall's hours are unknown."""
    text = (info.get("hours") or {}).get(DAYS[day.weekday()])
    if text is None:
        return None
    ranges = parse_day(text)
    for item in info.get("closed_dates") or []:
        if item["date"] != day.isoformat():
            continue
        part = item.get("part", "all")
        ranges = [r for r in ranges if part == "lunch" and r[0] >= DINNER_FROM
                  or part == "dinner" and r[0] < DINNER_FROM]
    return ranges


def fmt(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def status(info: dict, now: datetime | None = None) -> dict:
    """floor, today's hours text and whether the stall is open at `now` (Taipei time)."""
    now = (now or datetime.now(TAIPEI)).astimezone(TAIPEI)
    ranges = ranges_on(info, now.date())
    minute = now.hour * 60 + now.minute
    if ranges is None:
        today, open_now = None, None
    elif not ranges:
        today, open_now = "Closed today", False
    else:
        today = ", ".join(f"{fmt(a)}-{fmt(b)}" for a, b in ranges)
        open_now = any(a <= minute < b for a, b in ranges)
    return {"floor": info.get("floor"), "today_hours": today, "open_now": open_now,
            "hours_note": info.get("hours_note")}


@lru_cache(maxsize=4)
def _load(path: str, mtime: float) -> dict[int, dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {shop["id"]: shop for shop in data.get("shops", [])}


def shop_info(shop_id: int) -> dict:
    """The venues-file entry for a shop ({} when absent); re-read when the file changes."""
    try:
        return _load(str(VENUES), VENUES.stat().st_mtime).get(shop_id, {})
    except OSError:
        return {}
