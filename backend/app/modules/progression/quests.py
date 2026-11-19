"""Deterministic quest assignment, server event progress and reset settlement."""

import hashlib
from datetime import date, datetime, time, timedelta

from fastapi import HTTPException

from app.modules.notifications.interface import emit_progress
from app.modules.progression import rules
from app.modules.progression.evidence import TAIPEI, local_day
from app.modules.progression.models import QuestClaim


def period_start(day, period):
    return day if period == "daily" else day - timedelta(days=day.weekday())


def bounds(day, period):
    start = period_start(day, period)
    end = start + timedelta(days=1 if period == "daily" else 7)
    return (
        int(datetime.combine(start, time(), TAIPEI).timestamp()),
        int(datetime.combine(end, time(), TAIPEI).timestamp()),
    )


def assigned(user_id, day, period):
    start = period_start(day, period).isoformat()
    return sorted(
        rules.QUEST_POOLS[period],
        key=lambda q: hashlib.sha256(f"v1/{user_id}/{period}/{start}/{q.key}".encode()).digest(),
    )[: rules.QUEST_COUNT]


def quest_id(day, period, definition):
    return f"{period}:{period_start(day, period).isoformat()}:{definition.key}"


def progress_for(f, definition, start, end):
    rows = [r for r in f["rows"] if start <= r.occurred_at < end]
    meals = [r for r in rows if r.kind in ("meal", "together")]
    metric = definition.metric
    if metric == "lunch":
        return sum(11 <= datetime.fromtimestamp(r.occurred_at, TAIPEI).hour < 14 for r in meals)
    if metric == "new_dish":
        return sum(r.kind == "stamp" and r.ref.startswith("dish/") for r in rows)
    if metric == "new_stamps":
        return sum(r.kind == "stamp" for r in rows)
    if metric == "new_gold":
        return sum(r.kind == "gold" for r in rows)
    if metric == "different_venue":
        previous = {
            r.data.get("canteen_id")
            for r in f["rows"]
            if r.kind in ("meal", "together") and start - 86400 <= r.occurred_at < start
        }
        return sum(r.data.get("canteen_id") not in previous for r in meals) if previous else 0
    if metric == "meal_days":
        return len({local_day(r.occurred_at) for r in meals})
    if metric == "pair_days":
        from app.modules.progression.service import pair_runs

        return max((r["peak"] for r in pair_runs(rows).values()), default=0)
    kind = {"posts": "post", "plans": "plan", "photos": "photo", "tables": "together"}[metric]
    return sum(r.kind == kind for r in rows)


def quest_view(db, user_id, day, period, definition, f):
    start, end = bounds(day, period)
    identifier = quest_id(day, period, definition)
    record = db.get(QuestClaim, (user_id, identifier))
    progress = min(definition.target, progress_for(f, definition, start, end))
    completed = record is not None or progress >= definition.target
    return {
        "id": identifier,
        "period": period,
        "title": definition.title,
        "description": definition.description,
        "progress": definition.target if completed else progress,
        "target": definition.target,
        "status": "claimed"
        if record and record.claimed_at is not None
        else "completed"
        if completed
        else "active",
        "reward": rules.QUEST_REWARDS[period],
    }


def settle_quests(db, user_id, now):
    from app.modules.progression.service import facts, grant

    f = facts(db, user_id, now)
    days = {local_day(r.occurred_at) for r in f["rows"]}
    days.add(local_day(now))
    for period in rules.QUEST_POOLS:
        starts = {period_start(day, period) for day in days}
        for day in sorted(starts):
            _, end = bounds(day, period)
            for definition in assigned(user_id, day, period):
                view = quest_view(db, user_id, day, period, definition, f)
                if view["status"] == "active":
                    continue
                record = db.get(QuestClaim, (user_id, view["id"]))
                if record is None:
                    record = QuestClaim(user_id=user_id, quest_id=view["id"], completed_at=now)
                    db.add(record)
                    db.flush()
                    emit_progress(db, user_id, "quest_completed", view["id"])
                if end <= now and record.claimed_at is None:
                    reward = rules.QUEST_REWARDS[period]
                    grant(
                        db,
                        user_id,
                        "quest",
                        view["id"],
                        reward["xp"],
                        coins=reward["coins"],
                        at=end - 1,
                    )
                    record.claimed_at = now
    db.flush()


def quests(db, user_id, now=None):
    from app.modules.progression.service import facts, now_seconds

    now = now_seconds() if now is None else now
    today = local_day(now)
    f = facts(db, user_id, now)
    return {
        **{
            period: [
                quest_view(db, user_id, today, period, q, f)
                for q in assigned(user_id, today, period)
            ]
            for period in rules.QUEST_POOLS
        },
        "resets": {p: bounds(today, p)[1] for p in rules.QUEST_POOLS},
    }


def claim(db, user_id, identifier, now=None):
    from app.modules.progression.service import facts, grant, now_seconds, update_unlocks

    now = now_seconds() if now is None else now
    try:
        period, raw_day, key = identifier.split(":")
        day = date.fromisoformat(raw_day)
        if period not in rules.QUEST_POOLS or day > local_day(now):
            raise ValueError
        definition = next(
            q
            for q in assigned(user_id, day, period)
            if q.key == key and quest_id(day, period, q) == identifier
        )
    except (ValueError, StopIteration):
        raise HTTPException(404, "Quest unavailable") from None
    f = facts(db, user_id, now)
    view = quest_view(db, user_id, day, period, definition, f)
    if view["status"] != "completed":
        raise HTTPException(409, "This quest is not completed or has already been claimed")
    record = db.get(QuestClaim, (user_id, identifier))
    if record is None:
        record = QuestClaim(user_id=user_id, quest_id=identifier, completed_at=now)
        db.add(record)
        emit_progress(db, user_id, "quest_completed", identifier)
    reward = rules.QUEST_REWARDS[period]
    grant(db, user_id, "quest", identifier, reward["xp"], coins=reward["coins"], at=now)
    record.claimed_at = now
    db.flush()
    unlocks = update_unlocks(db, user_id, now)
    return {
        "quest": {**view, "status": "claimed"},
        "granted": reward,
        "level_before": f["level"],
        "level_after": facts(db, user_id, now)["level"],
        "unlocks": unlocks,
    }
