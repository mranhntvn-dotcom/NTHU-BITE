"""Read server records only; never accept reward facts from request bodies."""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.modules.capture.models import CaptureTicket
from app.modules.club.models import MealLog
from app.modules.food.models import DailyPlan
from app.modules.progression.models import Ledger
from app.modules.social.models import Post
from app.modules.together.community_models import Attendance, CreditLedger, Meal
from app.modules.together.models import MealPhoto, StreakEvent, TogetherSession

TAIPEI = ZoneInfo("Asia/Taipei")


def local_day(at):
    return datetime.fromtimestamp(at, TAIPEI).date()


@dataclass(frozen=True)
class Event:
    kind: str
    ref: str
    at: int
    data: dict = field(default_factory=dict)


def source_events(db, user_id, now):
    """Stable, chronological event stream, including soft-deleted accepted logs.

    One captured photo backs at most one meal log, matched by exact dish and
    Taiwan-local receipt day. A mismatched/backdated consumption day is not proof.
    Modern attendance needs a completed meal and at least two confirmed people;
    legacy GPS/test/manual provenance is kept distinct.
    """
    events = []
    allocations = list(
        db.scalars(select(Ledger).where(Ledger.user_id == user_id, Ledger.kind == "photo"))
    )
    backed = {r.ref for r in allocations}
    used_photos = {
        (r.data.get("photo_source", "post"), r.data["photo_ref"])
        for r in allocations
        if "photo_ref" in r.data
    }
    logs = list(
        db.scalars(
            select(MealLog)
            .where(MealLog.user_id == user_id)
            .order_by(MealLog.created_at, MealLog.id)
        )
    )
    posts = list(db.scalars(select(Post).where(Post.owner_id == user_id)))
    tickets = {
        r.target_id
        for r in db.scalars(
            select(CaptureTicket).where(
                CaptureTicket.user_id == user_id,
                CaptureTicket.target_id.is_not(None),
                CaptureTicket.purpose.in_(["blog", "question"]),
            )
        )
    }
    photos = defaultdict(list)
    for post in sorted(posts, key=lambda r: (r.created_at, r.id)):
        events.append(Event("post", post.id, post.created_at))
        if (
            post.media_key
            and post.id in tickets
            and post.dish_id is not None
            and ("post", post.id) not in used_photos
        ):
            photos[(post.dish_id, local_day(post.created_at))].append(post)
    for log in logs:
        events.append(
            Event(
                "meal",
                log.id,
                log.created_at,
                {
                    "dish_id": log.dish_id,
                    "dish_name": log.snapshot["dish_name"],
                    "canteen_id": log.snapshot["canteen_id"],
                    "canteen_name": log.snapshot["canteen_name"],
                    "verified": False,
                },
            )
        )
        day = local_day(log.created_at)
        candidates = photos[(log.dish_id, day)]
        if log.id not in backed and candidates and log.meal_date == day.isoformat():
            photo = candidates.pop(0)
            backed.add(log.id)
            events.append(
                Event(
                    "photo",
                    log.id,
                    max(log.created_at, photo.created_at),
                    {
                        "meal_ref": log.id,
                        "photo_ref": photo.id,
                        "photo_source": "post",
                        "dish_id": log.dish_id,
                        "dish_name": log.snapshot["dish_name"],
                        "canteen_id": log.snapshot["canteen_id"],
                        "canteen_name": log.snapshot["canteen_name"],
                        "verified": True,
                    },
                )
            )
    completed = list(
        db.scalars(
            select(Meal)
            .join(Attendance, Attendance.meal_id == Meal.id)
            .where(
                Attendance.user_id == user_id,
                Attendance.confirmed_at.is_not(None),
                Meal.status == "completed",
            )
        )
    )
    for meal in completed:
        people = list(
            db.scalars(
                select(Attendance).where(
                    Attendance.meal_id == meal.id,
                    Attendance.confirmed_at.is_not(None),
                    Attendance.rsvp == "accepted",
                )
            )
        )
        if len(people) < 2:
            continue
        at = max(a.confirmed_at for a in people)
        own = next(a for a in people if a.user_id == user_id)
        from app.modules.food.interface import venue

        canteen = venue(db, meal.canteen_id)
        data = {
            "canteen_id": canteen.id,
            "canteen_name": canteen.name,
            "dish_id": meal.dish_id,
            "verified": True,
            "hosted": meal.creator_id == user_id,
        }
        if meal.dish_id is not None:
            # Historical attendance remains valid even when a dish is no longer available.
            from app.modules.food.models import Dish

            dish = db.get(Dish, meal.dish_id)
            data["dish_name"] = dish.name if dish else "Former dish"
        events.append(Event("together", meal.id, max(at, own.confirmed_at), data))
    sessions = list(
        db.scalars(
            select(TogetherSession).where(
                (TogetherSession.inviter_id == user_id) | (TogetherSession.invitee_id == user_id),
                TogetherSession.status == "completed",
            )
        )
    )
    verified_sessions = {}
    for session in sessions:
        if not (
            session.inviter_confirmed
            and session.invitee_confirmed
            and session.verification == "gps"
            and session.gps_verified_at is not None
        ):
            continue
        verified_sessions[session.id] = session
        data = {
            "canteen_id": session.canteen_id,
            "verified": True,
            "hosted": session.inviter_id == user_id,
        }
        if session.canteen_id:
            from app.modules.food.interface import venue

            data["canteen_name"] = venue(db, session.canteen_id).name
        events.append(Event("together", session.id, session.completed_at, data))
    # Captured Together photos can back same-day logs at that venue. They cannot
    # assert a dish; use a one-to-one unverified log match inside the same canteen.
    for photo in db.scalars(select(MealPhoto).where(MealPhoto.owner_id == user_id)):
        session = db.get(TogetherSession, photo.session_id)
        photo_ref = f"{photo.id}/{photo.created_at}"
        if session is None or ("together", photo_ref) in used_photos:
            continue
        candidate = next(
            (
                log
                for log in logs
                if log.id not in backed
                and log.snapshot["canteen_id"] == session.canteen_id
                and local_day(log.created_at) == local_day(photo.created_at)
                and log.meal_date == local_day(photo.created_at).isoformat()
            ),
            None,
        )
        if candidate:
            backed.add(candidate.id)
            data = next(e.data for e in events if e.kind == "meal" and e.ref == candidate.id)
            events.append(
                Event(
                    "photo",
                    candidate.id,
                    max(candidate.created_at, photo.created_at),
                    {
                        **data,
                        "verified": True,
                        "photo_ref": photo_ref,
                        "photo_source": "together",
                        "meal_ref": candidate.id,
                    },
                )
            )
    for credit in db.scalars(select(CreditLedger).where(CreditLedger.credited == 1)):
        if user_id not in credit.attendees or credit.scope_key.startswith("group:"):
            continue
        if not any(m.id == credit.meal_id for m in completed):
            continue
        events.append(
            Event(
                "pair",
                f"{credit.scope_key}/{credit.meal_id}",
                credit.credited_at,
                {"pair": credit.scope_key, "recovery": bool(credit.recovery)},
            )
        )
    for credit in db.scalars(select(StreakEvent)):
        if credit.session_id in verified_sessions:
            events.append(
                Event(
                    "pair",
                    f"{credit.pair_key}/{credit.session_id}",
                    credit.credited_at,
                    {"pair": credit.pair_key, "recovery": credit.recovery},
                )
            )
    for plan in db.scalars(select(DailyPlan).where(DailyPlan.user_id == user_id)):
        for at in {plan.created_at, plan.updated_at}:
            if plan.plan_date == (local_day(at) + timedelta(days=1)).isoformat():
                events.append(Event("plan", f"{plan.id}/{at}", at))
    return sorted(
        (e for e in events if e.at is not None and e.at <= now), key=lambda e: (e.at, e.kind, e.ref)
    )
