"""Versioned meal proposals, individual RSVP and self-attested attendance."""

import time
import uuid
from itertools import combinations
from types import SimpleNamespace
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.interface import account_name
from app.modules.food.interface import shop_reference, validate_reference, venue
from app.modules.notifications.interface import emit
from app.modules.social.interface import blocked, pair_key
from app.modules.together.community import members, require_conversation
from app.modules.together.community_models import (
    Attendance,
    CreditLedger,
    GroupStreak,
    Meal,
    Member,
    Message,
)
from app.modules.together.community_schemas import MealResponse
from app.modules.together.matching import lock
from app.modules.together.models import Streak, StreakEvent
from app.modules.together.policy import decide_credit

router = APIRouter(prefix="/together", tags=["meal-plans"])


class MealInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    client_key: str = Field(min_length=8, max_length=64)
    canteen_id: int = Field(ge=1, le=2**63 - 1, strict=True)
    shop_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    dish_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    scheduled_at: int = Field(gt=0, le=2**40)
    timezone: str = Field(default="Asia/Taipei", min_length=1, max_length=64)
    note: str = Field(default="", max_length=300)
    previous_id: uuid.UUID | None = None


def attendance(db, meal):
    return list(
        db.scalars(
            select(Attendance).where(Attendance.meal_id == meal.id).order_by(Attendance.user_id)
        )
    )


def present_meal(db, meal, viewer):
    people = attendance(db, meal)
    inaccessible = any(blocked(db, viewer, a.user_id) for a in people)
    if inaccessible:
        return {"id": meal.id, "status": "unavailable", "attendees": [], "note": "Meal unavailable"}
    canteen = venue(db, meal.canteen_id)
    shop = shop_reference(db, meal.shop_id, meal.canteen_id)
    return {
        "id": meal.id,
        "creator_id": meal.creator_id,
        "status": meal.status,
        "revision": meal.revision,
        "previous_id": meal.previous_id,
        "canteen_id": meal.canteen_id,
        "canteen_name": canteen.name,
        "shop_id": meal.shop_id,
        "shop_name": shop.name if shop else None,
        "dish_id": meal.dish_id,
        "scheduled_at": meal.scheduled_at,
        "timezone": meal.timezone,
        "note": meal.note,
        "attendees": [
            {
                "user_id": a.user_id,
                "display_name": account_name(db, a.user_id),
                "rsvp": a.rsvp,
                "confirmed_at": a.confirmed_at,
            }
            for a in people
        ],
        "credited": [
            {"scope": r.scope_key, "attendees": r.attendees}
            for r in db.scalars(
                select(CreditLedger).where(
                    CreditLedger.meal_id == meal.id, CreditLedger.credited == 1
                )
            )
        ],
    }


def require_meal_writes(db, identifier, user_id):
    conversation = require_conversation(db, identifier, user_id)
    from app.modules.together.community_models import MatchConnection, SwipePair

    dating = db.scalar(
        select(SwipePair.connection_id).join(MatchConnection).where(
            MatchConnection.conversation_id == identifier
        )
    )
    if dating:
        raise HTTPException(410, "Dating meal dates have been removed.")
    return conversation


def require_meal(db, identifier, meal_id, user_id):
    conversation = require_conversation(db, identifier, user_id)
    row = db.get(Meal, meal_id)
    if row is None or row.conversation_id != identifier:
        raise HTTPException(404, "Meal unavailable")
    if any(blocked(db, user_id, a.user_id) for a in attendance(db, row)):
        raise HTTPException(404, "Meal unavailable")
    return conversation, row


@router.get("/conversations/{identifier}/meals", response_model=list[MealResponse])
def meals(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    require_conversation(db, identifier, user.id)
    rows = db.scalars(
        select(Meal)
        .where(Meal.conversation_id == identifier)
        .order_by(Meal.created_at.desc(), Meal.id)
        .limit(50)
    )
    return [present_meal(db, row, user.id) for row in rows]


@router.post("/conversations/{identifier}/meals", response_model=MealResponse)
def propose_meal(identifier: str, data: MealInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    require_meal_writes(db, identifier, user.id)
    existing = db.scalar(
        select(Meal).where(
            Meal.conversation_id == identifier,
            Meal.creator_id == user.id,
            Meal.client_key == data.client_key,
        )
    )
    if existing:
        return present_meal(db, existing, user.id)
    now = int(time.time())
    if not now < data.scheduled_at <= now + 366 * 86400:
        raise HTTPException(422, "Choose a meal time in the next year")
    try:
        if data.timezone not in ("Asia/Taipei", "UTC"):
            ZoneInfo(data.timezone)
    except (ZoneInfoNotFoundError, ValueError):
        raise HTTPException(422, "Choose a valid timezone") from None
    venue(db, data.canteen_id)
    shop_reference(db, data.shop_id, data.canteen_id)
    validate_reference(db, data.dish_id, data.canteen_id)
    participants = members(db, identifier)
    if len(participants) < 2:
        raise HTTPException(409, "Invite another person before planning a meal")
    previous = None
    if data.previous_id:
        _, previous = require_meal(db, identifier, str(data.previous_id), user.id)
        if (
            previous.status not in ("pending", "confirmed", "declined")
            or previous.scheduled_at <= now
        ):
            raise HTTPException(409, "This meal can no longer be revised")
        if db.scalar(select(Meal.id).where(Meal.previous_id == previous.id)):
            raise HTTPException(409, "A newer proposal already exists; use that version")
    meal = Meal(
        id=str(uuid.uuid4()),
        conversation_id=identifier,
        creator_id=user.id,
        client_key=data.client_key,
        previous_id=previous.id if previous else None,
        revision=previous.revision + 1 if previous else 1,
        status="pending",
        canteen_id=data.canteen_id,
        shop_id=data.shop_id,
        dish_id=data.dish_id,
        scheduled_at=data.scheduled_at,
        timezone=data.timezone,
        note=data.note,
        created_at=now,
    )
    db.add(meal)
    db.flush()
    for member in participants:
        db.add(
            Attendance(
                meal_id=meal.id,
                user_id=member.user_id,
                rsvp="accepted" if member.user_id == user.id else "pending",
            )
        )
        emit(
            db,
            member.user_id,
            user.id,
            "meal_invite",
            "conversation",
            identifier,
            detail_id=meal.id,
        )
    db.add(
        Message(
            conversation_id=identifier,
            sender_id=user.id,
            client_key="meal/" + meal.id,
            kind="meal",
            text="Meal invitation",
            reference_id=meal.id,
            created_at=now,
        )
    )
    db.commit()
    return present_meal(db, meal, user.id)


@router.post(
    "/conversations/{identifier}/meals/{meal_id}/rsvp/{action}", response_model=MealResponse
)
def meal_action(
    identifier: str,
    meal_id: str,
    action: Literal["accept", "decline", "cancel"],
    db=Depends(get_db),
    user=Depends(current_user),
):
    lock(db)
    require_meal_writes(db, identifier, user.id)
    conversation, meal = require_meal(db, identifier, meal_id, user.id)
    own = db.get(Attendance, (meal_id, user.id))
    if own is None:
        raise HTTPException(403, "You are not invited to this meal")
    if action == "cancel":
        if meal.creator_id != user.id and conversation.owner_id != user.id:
            raise HTTPException(403, "Only the host can cancel this meal")
        if meal.status not in ("pending", "confirmed", "cancelled"):
            raise HTTPException(409, "This meal has ended")
        if any(a.confirmed_at is not None for a in attendance(db, meal)):
            raise HTTPException(409, "Attendance has already started")
        meal.status = "cancelled"
    else:
        desired = "accepted" if action == "accept" else "declined"
        if meal.status not in ("pending", "confirmed", "declined") or own.confirmed_at is not None:
            raise HTTPException(409, "This meal has ended")
        if int(time.time()) >= meal.scheduled_at and own.rsvp != desired:
            raise HTTPException(409, "RSVP is closed after the meal starts")
        own.rsvp = desired
        db.flush()
        people = attendance(db, meal)
        accepted = sum(a.rsvp == "accepted" for a in people)
        if conversation.kind == "direct":
            meal.status = (
                "declined"
                if any(a.rsvp == "declined" for a in people)
                else ("confirmed" if accepted == 2 else "pending")
            )
        else:
            required = len(people) if meal.previous_id else 2
            meal.status = "confirmed" if accepted >= required else "pending"
        if meal.status == "confirmed" and meal.previous_id:
            ancestor = db.get(Meal, meal.previous_id)
            while ancestor and ancestor.status != "superseded":
                if (
                    ancestor.status not in ("pending", "confirmed", "declined")
                    or ancestor.scheduled_at <= int(time.time())
                    or any(a.confirmed_at is not None for a in attendance(db, ancestor))
                ):
                    raise HTTPException(409, "The earlier plan can no longer be replaced")
                ancestor.status = "superseded"
                ancestor = db.get(Meal, ancestor.previous_id) if ancestor.previous_id else None
    db.commit()
    return present_meal(db, meal, user.id)


class AttendanceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recover: bool = False


def credit(db, meal, scope, participants, now, recover, *, group=False):
    existing = db.get(CreditLedger, (meal.id, scope))
    if existing:
        # Later attendees receive only this meal's explicit attendance; no extra point.
        existing.attendees = sorted(set(existing.attendees) | set(participants))
        return
    if group:
        streak = db.get(GroupStreak, meal.conversation_id)
        if streak is None:
            streak = GroupStreak(conversation_id=meal.conversation_id, count=0, last_credit_at=None)
            db.add(streak)
    else:
        streak = db.get(Streak, scope)
        if streak is None:
            streak = Streak(pair_key=scope, count=0, last_credit_at=None)
            db.add(streak)
    events = [
        SimpleNamespace(credited_at=r.credited_at, recovery=bool(r.recovery))
        for r in db.scalars(
            select(CreditLedger).where(CreditLedger.scope_key == scope, CreditLedger.credited == 1)
        )
    ]
    if not group:
        events.extend(db.scalars(select(StreakEvent).where(StreakEvent.pair_key == scope)))
    decision = decide_credit(streak.count, streak.last_credit_at, events, now, recover)
    if decision.credited:
        streak.count, streak.last_credit_at = decision.count, now
    # Record denied credit too: a later retry must never turn the same meal into a new point.
    db.add(
        CreditLedger(
            meal_id=meal.id,
            scope_key=scope,
            credited_at=now,
            recovery=int(decision.recovered),
            credited=int(decision.credited),
            attendees=sorted(participants),
        )
    )


@router.post("/conversations/{identifier}/meals/{meal_id}/attendance", response_model=MealResponse)
def confirm_attendance(
    identifier: str,
    meal_id: str,
    data: AttendanceInput,
    db=Depends(get_db),
    user=Depends(current_user),
):
    lock(db)
    require_meal_writes(db, identifier, user.id)
    conversation, meal = require_meal(db, identifier, meal_id, user.id)
    now = int(time.time())
    own = db.get(Attendance, (meal_id, user.id))
    membership = db.get(Member, (identifier, user.id))
    if membership.joined_at > meal.created_at:
        raise HTTPException(403, "Only invited members may confirm attendance")
    if (
        meal.status not in ("confirmed", "completed")
        or own is None
        or own.rsvp != "accepted"
        or not meal.scheduled_at <= now <= meal.scheduled_at + 86400
    ):
        raise HTTPException(
            409, "Confirm only a meal you accepted, within 24 hours after its start"
        )
    if own.confirmed_at is None:
        own.confirmed_at, own.recover = now, int(data.recover)
    db.flush()
    people = [
        a
        for a in attendance(db, meal)
        if a.confirmed_at is not None and db.get(Member, (identifier, a.user_id)).left_at is None
    ]
    if len(people) >= 2:
        meal.status = "completed"
        for first, second in combinations(people, 2):
            if not blocked(db, first.user_id, second.user_id):
                credit(
                    db,
                    meal,
                    pair_key(first.user_id, second.user_id),
                    [first.user_id, second.user_id],
                    now,
                    bool(first.recover and second.recover),
                )
        if conversation.kind == "group":
            credit(
                db,
                meal,
                "group:" + conversation.id,
                [a.user_id for a in people],
                now,
                all(a.recover for a in people),
                group=True,
            )
    from app.modules.progression.interface import reconcile
    if meal.status == "completed":
        for person in people:
            reconcile(db, person.user_id)
    db.commit()
    return present_meal(db, meal, user.id)
