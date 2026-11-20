"""Transactional reward accounting. Callers serialize writes with BEGIN IMMEDIATE."""

import time
from collections import Counter, defaultdict
import random
from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select

from app.modules.club.avatar_catalog import ITEM_BY_ID, ITEMS
from app.modules.club.models import ClubPreference
from app.modules.food.interface import matching_catalog
from app.modules.progression import rules
from app.modules.progression.evidence import TAIPEI, local_day, source_events
from app.modules.progression.models import Ledger, Unlock, Visibility


def now_seconds():
    return int(time.time())


def balances(db, user_id):
    xp, coins = db.execute(
        select(
            func.coalesce(func.sum(Ledger.xp), 0), func.coalesce(func.sum(Ledger.coins), 0)
        ).where(Ledger.user_id == user_id)
    ).one()
    return int(xp), int(coins)


def grant(db, user_id, kind, ref, xp, *, coins=0, at=None, data=None):
    """Internal-only award; duplicate (user, kind, ref) never mutates balances."""
    ref = str(ref)
    prior = db.scalar(
        select(Ledger.id).where(Ledger.user_id == user_id, Ledger.kind == kind, Ledger.ref == ref)
    )
    if prior is not None:
        return False
    before, balance = balances(db, user_id)
    if xp < 0 or balance + coins < 0:
        raise ValueError("Invalid progression ledger delta")
    at = now_seconds() if at is None else at
    db.add(
        Ledger(
            user_id=user_id, kind=kind, ref=ref, xp=xp, coins=coins, occurred_at=at, data=data or {}
        )
    )
    db.flush()
    for level in range(rules.level_for_xp(before) + 1, rules.level_for_xp(before + xp) + 1):
        grant(db, user_id, "level", str(level), 0, coins=rules.LEVEL_COINS * level, at=at)
    return True


def entries(db, user_id):
    return list(
        db.scalars(
            select(Ledger).where(Ledger.user_id == user_id).order_by(Ledger.occurred_at, Ledger.id)
        )
    )


def stamp_records(rows):
    result = {"dish": {}, "venue": {}}
    for row in rows:
        if row.kind not in ("meal", "together", "photo"):
            continue
        for kind, field in (("dish", "dish_id"), ("venue", "canteen_id")):
            identifier = row.data.get(field)
            if identifier is None:
                continue
            group = result[kind]
            if identifier not in group:
                group[identifier] = {
                    "id": identifier,
                    "first_at": row.occurred_at,
                    "gold_at": None,
                    "data": row.data,
                }
            if row.data.get("verified") and group[identifier]["gold_at"] is None:
                group[identifier]["gold_at"] = row.occurred_at
    return result


def pair_runs(rows):
    """Count distinct credited Taipei days, never the legacy meal-credit counter."""
    pairs = defaultdict(list)
    for row in rows:
        if row.kind == "pair":
            pairs[row.data["pair"]].append(row)
    result = {}
    for pair, events in pairs.items():
        days, last, peak, crossings = set(), None, 0, {}
        for event in events:
            gap = event.occurred_at - last if last is not None else None
            if gap is None or gap > 120 * 3600 or (gap > 72 * 3600 and not event.data["recovery"]):
                days = set()
            days.add(local_day(event.occurred_at))
            last = event.occurred_at
            peak = max(peak, len(days))
            for target in rules.STREAK_REWARDS:
                if len(days) >= target:
                    crossings.setdefault(target, event.occurred_at)
        result[pair] = {"peak": peak, "current": len(days), "last": last, "crossings": crossings}
    return result


def facts(db, user_id, now=None):
    now = now_seconds() if now is None else now
    rows = entries(db, user_id)
    stamps = stamp_records(rows)
    meals = [r for r in rows if r.kind in ("meal", "together")]
    days = {}
    for row in meals:
        days.setdefault(local_day(row.occurred_at), row.occurred_at)
    nights = [r for r in meals if datetime.fromtimestamp(r.occurred_at, TAIPEI).hour >= 21]
    verified_nights = {r.ref for r in rows if r.kind == "photo"}
    gold_nights = [r for r in nights if r.data.get("verified") or r.ref in verified_nights]
    times = {
        "dishes": [s["first_at"] for s in stamps["dish"].values()],
        "venues": [s["first_at"] for s in stamps["venue"].values()],
        "gold": [
            s["gold_at"]
            for group in stamps.values()
            for s in group.values()
            if s["gold_at"] is not None
        ],
        "gold_venues": [s["gold_at"] for s in stamps["venue"].values() if s["gold_at"] is not None],
        "meal_days": list(days.values()),
        "hosted": [r.occurred_at for r in meals if r.data.get("hosted")],
        "posts": [r.occurred_at for r in rows if r.kind == "post"],
        "night": [r.occurred_at for r in nights],
        "night_verified": [r.occurred_at for r in gold_nights],
    }
    season_id = datetime.fromtimestamp(now, TAIPEI).strftime("%Y-%m")
    season_xps = defaultdict(int)
    for row in rows:
        season_xps[datetime.fromtimestamp(row.occurred_at, TAIPEI).strftime("%Y-%m")] += row.xp
    season_xp = season_xps[season_id]
    xp, coins = balances(db, user_id)
    pairs = pair_runs(rows)
    return {
        **{key: len(value) for key, value in times.items()},
        "times": times,
        "rows": rows,
        "records": stamps,
        "pairs": pairs,
        "pair_days": max((p["peak"] for p in pairs.values()), default=0),
        "xp": xp,
        "coins": coins,
        "level": rules.level_for_xp(xp),
        "season_xp": season_xp,
        "season_id": season_id,
        "season_xps": dict(season_xps),
        "all_venues": len(matching_catalog(db)["canteens"]),
    }


def milestone_views(f):
    result = []
    for key, label, metric, target, xp, unlock_key in rules.MILESTONES:
        target = f["all_venues"] if target == "all" else target
        result.append(
            {
                "id": key,
                "label": label,
                "progress": min(f[metric], target),
                "target": target,
                "reached": target > 0 and f[metric] >= target,
                "reward": {"xp": xp, "unlock_key": unlock_key},
            }
        )
    return result


def achievements(db, user_id, *, f=None):
    f = f or facts(db, user_id)
    result = []
    for key, label, metric, targets in rules.ACHIEVEMENTS:
        tier = None
        for index, target in enumerate(targets):
            progress = f["night_verified"] if key == "night_owl" and index == 2 else f[metric]
            if progress >= target:
                tier = rules.TIERS[index]
            else:
                break
        next_index = rules.TIERS.index(tier) + 1 if tier else 0
        result.append(
            {
                "id": key,
                "label": label,
                "tier": tier,
                "progress": f["night_verified"]
                if key == "night_owl" and next_index == 2
                else f[metric],
                "next_target": targets[next_index] if next_index < len(targets) else None,
            }
        )
    return result


def unlock_view(row):
    item_id, color_id = row.key.split(":", 1)
    item = next(i for i in ITEMS if i["id"] == item_id)
    color = next(c for c in item["colors"] if c["id"] == color_id)
    return {
        "key": row.key,
        "label": f"{item['label']} · {color['label']}",
        "rarity": rules.UNLOCKS[row.key][0],
        "source_text": row.source_text,
    }


def award_unlock(db, user_id, key, text, now):
    if db.get(Unlock, (user_id, key)) is not None:
        return None
    row = Unlock(user_id=user_id, key=key, source_text=text, unlocked_at=now)
    db.add(row)
    db.flush()
    return unlock_view(row)


def update_unlocks(db, user_id, now):
    f = facts(db, user_id, now)
    unlocked = []
    for key, (rarity, kind, text, metric, target, _) in rules.UNLOCKS.items():
        if kind == "shop":
            continue
        target = f["all_venues"] if target == "all" else target
        progress = (
            f["season_xps"].get(rules.SEASON_UNLOCKS[key], 0) if kind == "season" else f[metric]
        )
        if target > 0 and progress >= target:
            source = text
            value = award_unlock(db, user_id, key, source, now)
            if value:
                unlocked.append(value)
    return unlocked


def synchronize(db, user_id, *, now=None):
    """Reconcile source facts and settle rewards atomically with the source write/read.

    Capped actions still get a zero-XP evidence row, keeping deletion/retry and
    first-time stamp accounting stable. No public endpoint accepts grant deltas.
    """
    now = now_seconds() if now is None else now
    existing = entries(db, user_id)
    counts = Counter(
        (r.kind, local_day(r.occurred_at)) for r in existing if r.kind in ("meal", "post")
    )
    known = {(r.kind, r.ref) for r in existing}
    for event in source_events(db, user_id, now):
        if (event.kind, event.ref) in known:
            continue
        amount = rules.XP.get(event.kind, 0)
        if event.kind in ("meal", "post"):
            cap = rules.DAILY_MEAL_CAP if event.kind == "meal" else rules.DAILY_POST_CAP
            amount = (
                (rules.XP["meal"] if event.kind == "meal" else rules.POST_XP)
                if counts[(event.kind, local_day(event.at))] < cap
                else 0
            )
            counts[(event.kind, local_day(event.at))] += 1
        grant(db, user_id, event.kind, event.ref, amount, at=event.at, data=event.data)
    f = facts(db, user_id, now)
    for kind, group in f["records"].items():
        for identifier, record in group.items():
            grant(
                db, user_id, "stamp", f"{kind}/{identifier}", rules.XP[kind], at=record["first_at"]
            )
            if record["gold_at"] is not None:
                grant(
                    db,
                    user_id,
                    "gold",
                    f"{kind}/{identifier}",
                    rules.XP["gold"],
                    at=record["gold_at"],
                )
    for pair, run in f["pairs"].items():
        for target, at in run["crossings"].items():
            grant(
                db,
                user_id,
                "pair_milestone",
                f"{pair}/{target}",
                rules.STREAK_REWARDS[target],
                at=at,
            )
    for definition, view in zip(rules.MILESTONES, milestone_views(f), strict=True):
        if view["reached"]:
            at = sorted(f["times"][definition[2]])[view["target"] - 1]
            grant(db, user_id, "milestone", view["id"], view["reward"]["xp"], at=at)
    for key, _label, metric, targets in rules.ACHIEVEMENTS:
        for index, target in enumerate(targets):
            times = f["times"]["night_verified" if key == "night_owl" and index == 2 else metric]
            if len(times) >= target:
                grant(
                    db,
                    user_id,
                    "achievement",
                    f"{key}/{rules.TIERS[index]}",
                    rules.ACHIEVEMENT_XP[index],
                    at=sorted(times)[target - 1],
                )
    from app.modules.progression.quests import settle_quests

    settle_quests(db, user_id, now)
    update_unlocks(db, user_id, now)


def collection(db, user_id, *, f=None):
    from app.modules.club.wardrobe import appearance_for

    f = f or facts(db, user_id)
    owned = {r.key for r in db.scalars(select(Unlock).where(Unlock.user_id == user_id))}
    equipped = appearance_for(db, user_id).clothing.model_dump()
    equipped_keys = {f"{v['item']}:{v['color']}" for v in equipped.values() if v}
    result = []
    for item in ITEMS:
        for color in item["colors"]:
            key = f"{item['id']}:{color['id']}"
            rule = rules.UNLOCKS.get(key)
            if rule:
                rarity, kind, text, metric, target, price = rule
                target = f["all_venues"] if target == "all" else target
                progress = min(
                    f["season_xps"].get(rules.SEASON_UNLOCKS[key], 0)
                    if kind == "season"
                    else f[metric],
                    target,
                )
            else:
                rarity, kind, text, progress, target, price = (
                    "Common",
                    "default",
                    "Free from the start.",
                    1,
                    1,
                    None,
                )
            result.append(
                {
                    "key": key,
                    "item": item["id"],
                    "color": color["id"],
                    "slot": item["slot"],
                    "label": f"{item['label']} · {color['label']}",
                    "rarity": rarity,
                    "unlocked": rule is None or key in owned,
                    "equipped": key in equipped_keys,
                    "rule": {"kind": kind, "text": text, "progress": progress, "target": target},
                    "price_coins": price,
                }
            )
    return {"items": result}


def collection_summary(db, user_id, *, f=None):
    items = collection(db, user_id, f=f)["items"]
    return {"unlocked": sum(i["unlocked"] for i in items), "total": len(items)}


def frame(db, user_id):
    items = collection(db, user_id)["items"]
    return max(
        (i["rarity"] for i in items if i["equipped"] and i["unlocked"]),
        key=rules.RARITIES.index,
        default="Common",
    )


def me(db, user_id):
    f = facts(db, user_id)
    level = f["level"]
    return {
        "level": level,
        "xp": f["xp"],
        "xp_into_level": f["xp"] - rules.xp_to_level(level),
        "xp_for_next_level": rules.xp_to_level(level + 1) - rules.xp_to_level(level)
        if level < rules.MAX_LEVEL
        else 0,
        "coins": f["coins"],
        "season": {
            "id": f["season_id"],
            "xp": f["season_xp"],
            "tier": sum(f["season_xp"] >= t for t in rules.SEASON_TIERS),
        },
        "stamps": {k: f[k] for k in ("dishes", "venues", "gold")},
        "collection": collection_summary(db, user_id, f=f),
        "daily": daily_status(db, user_id),
        "unseen_unlocks": [
            unlock_view(r)
            for r in db.scalars(
                select(Unlock)
                .where(Unlock.user_id == user_id, Unlock.seen_at.is_(None))
                .order_by(Unlock.key)
            )
        ],
    }


def stamps(db, user_id):
    f = facts(db, user_id)
    catalog = matching_catalog(db)
    result = {"venues": [], "dishes": [], "milestones": milestone_views(f)}
    for venue in sorted(catalog["canteens"], key=lambda v: v["id"]):
        record = f["records"]["venue"].get(venue["id"])
        result["venues"].append(
            {
                "canteen_id": venue["id"],
                "name": venue["name"],
                "tier": "none"
                if record is None
                else "gold"
                if record["gold_at"] is not None
                else "paper",
                "first_at": record["first_at"] if record else None,
            }
        )
    for identifier, record in sorted(f["records"]["dish"].items()):
        result["dishes"].append(
            {
                "dish_id": identifier,
                "name": record["data"].get("dish_name", "Former dish"),
                "canteen_name": record["data"].get("canteen_name", "Former venue"),
                "tier": "gold" if record["gold_at"] is not None else "paper",
                "first_at": record["first_at"],
            }
        )
    return result


def daily_streak(db, user_id, today):
    """(claimed_today, live streak); the streak is 0 once a Taipei day was missed."""
    last = db.scalar(
        select(Ledger)
        .where(Ledger.user_id == user_id, Ledger.kind == "daily")
        .order_by(Ledger.ref.desc())
    )
    if last is None:
        return False, 0
    if last.ref == today.isoformat():
        return True, last.data["streak"]
    live = last.ref == (today - timedelta(days=1)).isoformat()
    return False, last.data["streak"] if live else 0


def daily_status(db, user_id, now=None):
    today = local_day(now_seconds() if now is None else now)
    claimed, streak = daily_streak(db, user_id, today)
    day = (streak - 1) % 7 + 1 if claimed else streak % 7 + 1
    return {"claimed_today": claimed, "day": day, "coins_today": rules.DAILY_REWARDS[day - 1]}


def claim_daily(db, user_id, now=None):
    now = now_seconds() if now is None else now
    today = local_day(now)
    status = daily_status(db, user_id, now)
    if status["claimed_today"]:
        raise HTTPException(409, "Already claimed today")
    streak = daily_streak(db, user_id, today)[1] + 1
    grant(
        db, user_id, "daily", today.isoformat(), 0,
        coins=status["coins_today"], at=now, data={"streak": streak},
    )
    return {
        "day": status["day"],
        "coins": status["coins_today"],
        "streak": streak,
        "next_claim_date": (today + timedelta(days=1)).isoformat(),
    }


def shop_keys(now=None):
    today = local_day(now_seconds() if now is None else now)
    pool = sorted(k for k, v in rules.UNLOCKS.items() if v[1] == "shop")
    return today, random.Random(today.isoformat()).sample(pool, rules.SHOP_SIZE)


def shop(db, user_id, now=None):
    now = now_seconds() if now is None else now
    today, keys = shop_keys(now)
    owned = {r.key for r in db.scalars(select(Unlock).where(Unlock.user_id == user_id))}
    midnight = datetime.combine(today + timedelta(days=1), datetime.min.time(), tzinfo=TAIPEI)
    items = []
    for key in keys:
        item_id, color_id = key.split(":")
        entry = next(c for c in ITEM_BY_ID[item_id]["colors"] if c["id"] == color_id)
        rarity, _, _, _, _, price = rules.UNLOCKS[key]
        items.append(
            {
                "key": key,
                "item": item_id,
                "color": color_id,
                "label": f"{ITEM_BY_ID[item_id]['label']} · {entry['label']}",
                "rarity": rarity,
                "price_coins": price,
                "owned": key in owned,
                "icon": ITEM_BY_ID[item_id]["icon"],
            }
        )
    return {"date": today.isoformat(), "refreshes_at": int(midnight.timestamp()), "items": items}


def buy(db, user_id, key, now=None):
    known = {i["key"]: i for i in collection(db, user_id)["items"]}
    if key not in known:
        raise HTTPException(404, "Collection item unavailable")
    item = known[key]
    if item["rule"]["kind"] != "shop" or item["rarity"] not in ("Common", "Rare", "Epic"):
        raise HTTPException(422, "This item is not for sale")
    if key not in shop_keys(now)[1]:
        raise HTTPException(409, "Not in today's shop")
    if item["unlocked"]:
        raise HTTPException(409, "You already own this item")
    balance = balances(db, user_id)[1]
    if balance < item["price_coins"]:
        raise HTTPException(409, "You have too few Bite Coins")
    grant(db, user_id, "purchase", key, 0, coins=-item["price_coins"])
    award_unlock(db, user_id, key, item["rule"]["text"], now_seconds())
    return {"key": key, "coins_left": balances(db, user_id)[1]}


def visibility(db, user_id):
    row = db.get(Visibility, user_id)
    preference = db.get(ClubPreference, user_id)
    return {
        **{
            k: getattr(row, k) if row else v
            for k, v in rules.VISIBILITY_DEFAULTS.items()
            if k != "leaderboard_opt_in"
        },
        "leaderboard_opt_in": bool(preference and preference.leaderboard_opt_in),
    }


def save_visibility(db, user_id, values):
    row = db.get(Visibility, user_id)
    if row is None:
        row = Visibility(user_id=user_id)
        db.add(row)
    for key, value in values.items():
        if key != "leaderboard_opt_in":
            setattr(row, key, value)
    if "leaderboard_opt_in" in values:
        preference = db.get(ClubPreference, user_id)
        if preference is None:
            preference = ClubPreference(user_id=user_id)
            db.add(preference)
        preference.leaderboard_opt_in = values["leaderboard_opt_in"]
    db.flush()
    return visibility(db, user_id)
