"""Visibility-filtered public projections; never serialize private meal facts."""

from fastapi import HTTPException
from sqlalchemy import select

from app.modules.auth.interface import account_by_id, account_name
from app.modules.club.models import ClubPreference
from app.modules.progression import service
from app.modules.social.interface import are_friends, blocked, can_view_profile
from app.modules.social.models import Follow


def public_progress(db, viewer, target):
    if account_by_id(db, target) is None or blocked(db, viewer, target):
        raise HTTPException(404, "Progress unavailable")
    # Per-field sharing does not widen the canonical account privacy gate.
    if not can_view_profile(db, viewer, target):
        raise HTTPException(404, "Progress unavailable")
    service.synchronize(db, target)
    flags = service.visibility(db, target)
    f = service.facts(db, target)
    value = {}
    if flags["show_level"]:
        value["level"] = f["level"]
    if flags["show_collection"]:
        value["frame"] = service.frame(db, target)
        value["collection"] = {
            **service.collection_summary(db, target, f=f),
            "items": [
                {k: item[k] for k in ("key", "label", "rarity")}
                for item in service.collection(db, target, f=f)["items"]
                if item["unlocked"]
            ],
        }
    if flags["show_stamps"]:
        venues = service.stamps(db, target)["venues"]
        value["stamps"] = {
            "dishes": f["dishes"],
            "gold": f["gold"],
            "venues": [
                {k: r[k] for k in ("canteen_id", "name", "tier")}
                for r in venues
                if r["tier"] != "none"
            ],
        }
    if flags["show_badges"]:
        value["badges"] = [
            {k: a[k] for k in ("id", "label", "tier")}
            for a in service.achievements(db, target, f=f)
            if a["tier"]
        ]
    if flags["show_streaks"]:
        streaks = []
        now = service.now_seconds()
        for pair, run in f["pairs"].items():
            ids = pair.split(":")
            partner = next((p for p in ids if p != target), None)
            if partner is None or blocked(db, viewer, partner):
                continue
            entry = {"count": run["current"] if now - run["last"] <= 120 * 3600 else 0}
            if service.visibility(db, partner)["show_streaks"] and can_view_profile(
                db, viewer, partner
            ):
                entry["partner_name"] = account_name(db, partner)
            streaks.append(entry)
        value["streaks"] = streaks
    return value


def leaderboard(db, viewer, scope, period):
    preference = db.get(ClubPreference, viewer)
    faculty = preference.faculty if preference else None
    if scope == "faculty" and not faculty:
        return {"items": [], "self_rank": None}
    if scope == "friends":
        candidates = {viewer} | {
            uid
            for uid in db.scalars(
                select(Follow.target_id).where(Follow.owner_id == viewer, Follow.status == "active")
            )
            if are_friends(db, viewer, uid)
        }
    else:
        candidates = {
            p.user_id
            for p in db.scalars(
                select(ClubPreference).where(ClubPreference.leaderboard_opt_in.is_(True))
            )
            if scope != "faculty" or (p.faculty or "").casefold() == faculty.casefold()
        }
    items = []
    for uid in sorted(candidates):
        flags = service.visibility(db, uid)
        if (
            not flags["show_level"]
            or blocked(db, viewer, uid)
            or not can_view_profile(db, viewer, uid)
        ):
            continue
        service.synchronize(db, uid)
        f = service.facts(db, uid)
        items.append(
            {
                "user_id": uid,
                "display_name": account_name(db, uid),
                "level": f["level"],
                "frame": service.frame(db, uid) if flags["show_collection"] else None,
                "xp": f["season_xp"] if period == "season" else f["xp"],
                "is_self": uid == viewer,
            }
        )
    items.sort(key=lambda r: (-r["xp"], r["user_id"]))
    items = [{"rank": rank, **row} for rank, row in enumerate(items, 1)]
    return {"items": items, "self_rank": next((r["rank"] for r in items if r["is_self"]), None)}
