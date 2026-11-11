"""Server-derived activity and private journal summaries, never health scores."""

import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.modules.club.models import MealLog
from app.modules.social.interface import photo_activity_times

TAIPEI = ZoneInfo("Asia/Taipei")


def now_seconds():
    return int(time.time())


def local_date(timestamp):
    return datetime.fromtimestamp(timestamp, TAIPEI).date()


def own_logs(db, user_id):
    return list(
        db.scalars(
            select(MealLog)
            .where(MealLog.user_id == user_id, MealLog.deleted.is_(False))
            .order_by(MealLog.meal_date.desc(), MealLog.created_at.desc(), MealLog.id)
        )
    )


def activity_points(rows):
    # Receipt dates are authoritative for credit, never the user-declared consumption date.
    per_day = Counter(local_date(row.created_at) for row in rows)
    return sum(min(count, 4) * 10000 for count in per_day.values())


def total_activity_points(db, user_id, rows=None):
    meals = own_logs(db, user_id) if rows is None else rows
    photo_days = {local_date(stamp) for stamp in photo_activity_times(db, user_id)}
    return activity_points(meals) + len(photo_days) * 50000


def summarize(rows):
    spend = [r.actual_spend_twd for r in rows if r.actual_spend_twd is not None]
    kcal = [r.snapshot["calories_kcal"] for r in rows if r.snapshot["calories_kcal"] is not None]
    return {
        "meal_count": len(rows),
        "actual_spend_twd": sum(spend) if spend else None,
        "spend_coverage": len(spend),
        "catalog_estimate_twd": sum(r.snapshot["price_twd"] for r in rows),
        "known_kcal": sum(kcal) if kcal else None,
        "total_kcal": sum(kcal) if rows and len(kcal) == len(rows) else None,
        "nutrition_coverage": len(kcal),
    }


def stats(db, user_id, period):
    all_rows = own_logs(db, user_id)
    today = local_date(now_seconds())
    days = 7 if period == "week" else 30
    start = today - timedelta(days=days - 1)
    rows = [r for r in all_rows if start.isoformat() <= r.meal_date <= today.isoformat()]
    by_day = defaultdict(list)
    by_canteen = defaultdict(list)
    for row in rows:
        by_day[row.meal_date].append(row)
        by_canteen[row.snapshot["canteen_id"]].append(row)
    heatmap = []
    for identifier, visits in by_canteen.items():
        counts = Counter(r.meal_date for r in visits)
        heatmap.append(
            {
                "canteen_id": identifier,
                "canteen_name": visits[0].snapshot["canteen_name"],
                "meal_count": len(visits),
                "days": [{"date": day, "count": count} for day, count in sorted(counts.items())],
            }
        )
    cp = total_activity_points(db, user_id, all_rows)
    badges = []
    if all_rows:
        badges.append(
            {
                "id": "first-log",
                "name": "First chapter",
                "description": "Recorded your first meal in the journal.",
            }
        )
    if len({r.snapshot["canteen_id"] for r in all_rows}) >= 3:
        badges.append(
            {
                "id": "three-canteens",
                "name": "Campus explorer",
                "description": "Logged meals at three different canteens.",
            }
        )
    if len({r.meal_date for r in all_rows}) >= 7:
        badges.append(
            {
                "id": "seven-days",
                "name": "Seven chapters",
                "description": "Kept a journal on seven distinct days, at your own pace.",
            }
        )
    trend = []
    for n in range(days):
        day = (start + timedelta(days=n)).isoformat()
        trend.append({"date": day, **summarize(by_day[day])})
    return {
        **summarize(rows),
        "period": period,
        "start_date": start.isoformat(),
        "end_date": today.isoformat(),
        "cp": cp,
        "level": cp // 100000 + 1,
        "next_level_cp": (cp // 100000 + 1) * 100000,
        "badges": badges,
        "trend": trend,
        "heatmap": sorted(heatmap, key=lambda r: (-r["meal_count"], r["canteen_id"])),
    }
