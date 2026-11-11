"""Consent-based memories, food stories and an actual friends-group table."""

import time
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.customization import STORY_PROMPTS, own_food_profile, preferences_for
from app.modules.auth.interface import account_name
from app.modules.food.interface import matching_catalog
from app.modules.social.interface import blocked, can_discover, can_view_profile
from app.modules.together.community import members, require_conversation
from app.modules.together.community_models import Attendance, MatchConnection, Meal, Message
from app.modules.together.experience_models import (
    MatchReceipt,
    TableBoard,
    TableSuggestion,
    TableVote,
    TicketConsent,
)
from app.modules.together.experience_schemas import (
    GroupTableResponse,
    MatchMomentResponse,
    MealTicketPageResponse,
    MealTicketResponse,
    SharedStoryResponse,
)
from app.modules.together.matching import lock

router = APIRouter(tags=["together-experiences"])


def catalog_item(db, kind, reference):
    source = "dishes" if kind == "dish" else "shops"
    result = next((r for r in matching_catalog(db)[source] if r["id"] == reference), None)
    if result is None:
        raise HTTPException(422, "This menu item is unavailable")
    return result


@router.get("/together/conversations/{identifier}/match-moment", response_model=MatchMomentResponse)
def match_moment(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    require_conversation(db, identifier, user.id)
    match = db.scalar(
        select(MatchConnection).where(
            MatchConnection.conversation_id == identifier, MatchConnection.status == "active"
        )
    )
    return {
        "show": bool(
            match
            and preferences_for(db, user.id)["celebrate_matches"]
            and db.get(MatchReceipt, (identifier, user.id)) is None
        )
    }


@router.post(
    "/together/conversations/{identifier}/match-moment", response_model=MatchMomentResponse
)
def acknowledge_match(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    require_conversation(db, identifier, user.id)
    match = db.scalar(
        select(MatchConnection).where(
            MatchConnection.conversation_id == identifier, MatchConnection.status == "active"
        )
    )
    if match and db.get(MatchReceipt, (identifier, user.id)) is None:
        db.add(MatchReceipt(conversation_id=identifier, user_id=user.id, seen_at=int(time.time())))
    db.commit()
    return {"show": False}


class StoryShare(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt_id: str = Field(max_length=40)
    client_key: str = Field(min_length=8, max_length=64)


@router.post("/together/conversations/{identifier}/food-story", response_model=SharedStoryResponse)
def share_story(identifier: str, data: StoryShare, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    require_conversation(db, identifier, user.id)
    previous = db.scalar(
        select(Message).where(
            Message.conversation_id == identifier,
            Message.sender_id == user.id,
            Message.client_key == data.client_key,
        )
    )
    if previous:
        return {"id": previous.id}
    story = next(
        (s for s in own_food_profile(db, user.id).stories if s.prompt_id == data.prompt_id), None
    )
    if story is None:
        raise HTTPException(404, "Food story unavailable")
    # Explicit sharing copies only the chosen text, never a link granting profile access.
    row = Message(
        conversation_id=identifier,
        sender_id=user.id,
        client_key=data.client_key,
        kind="text",
        text=STORY_PROMPTS[story.prompt_id] + "\n" + story.answer,
        created_at=int(time.time()),
    )
    db.add(row)
    db.commit()
    return {"id": row.id}


def ticket(db, meal, viewer, *, profile=False):
    people = list(
        db.scalars(
            select(Attendance)
            .where(Attendance.meal_id == meal.id, Attendance.confirmed_at.is_not(None))
            .order_by(Attendance.user_id)
        )
    )
    if meal.status != "completed" or len(people) < 2:
        return None
    ids = [p.user_id for p in people]
    if any(blocked(db, viewer, p) for p in ids):
        return None
    # Consent never defeats another attendee's current account privacy or restrictions.
    public = all(
        (consent := db.get(TicketConsent, (meal.id, p))) is not None
        and consent.public
        and can_view_profile(db, viewer, p)
        for p in ids
    )
    if (profile or viewer not in ids) and not public:
        return None
    catalog = matching_catalog(db)
    canteen = next(
        (c["name"] for c in catalog["canteens"] if c["id"] == meal.canteen_id), "Our table"
    )
    shop = next((s["name"] for s in catalog["shops"] if s["id"] == meal.shop_id), None)
    dish = next((d["name"] for d in catalog["dishes"] if d["id"] == meal.dish_id), None)
    own = db.get(TicketConsent, (meal.id, viewer))
    return {
        "id": meal.id,
        "place": shop or canteen,
        "dish": dish,
        "scheduled_at": meal.scheduled_at,
        "timezone": meal.timezone,
        "attendees": [{"user_id": p, "display_name": account_name(db, p)} for p in ids],
        "public": public,
        "own_consent": bool(own and own.public),
        "can_manage": viewer in ids,
        "consent_count": sum(
            bool((c := db.get(TicketConsent, (meal.id, p))) and c.public) for p in ids
        ),
    }


@router.get("/together/meal-tickets", response_model=MealTicketPageResponse)
def meal_tickets(
    target: uuid.UUID | None = None,
    offset: int = Query(0, ge=0),
    db=Depends(get_db),
    user=Depends(current_user),
):
    owner = str(target) if target else user.id
    if not can_discover(db, user.id, owner) or not can_view_profile(db, user.id, owner):
        raise HTTPException(404, "Meal memories unavailable")
    # Apply access policy before pagination; denied records cannot expose metadata.
    rows = db.scalars(
        select(Meal)
        .join(Attendance, Attendance.meal_id == Meal.id)
        .where(
            Attendance.user_id == owner,
            Attendance.confirmed_at.is_not(None),
            Meal.status == "completed",
        )
        .order_by(Meal.scheduled_at.desc(), Meal.id)
    )
    result = []
    for meal in rows:
        item = ticket(db, meal, user.id, profile=owner != user.id)
        if item is not None:
            result.append(item)
        if len(result) >= offset + 21:
            break
    return {
        "items": result[offset : offset + 20],
        "next_offset": offset + 20 if len(result) > offset + 20 else None,
    }


class ConsentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    public: bool


@router.put("/together/meal-tickets/{meal_id}/consent", response_model=MealTicketResponse)
def ticket_consent(
    meal_id: uuid.UUID, data: ConsentInput, db=Depends(get_db), user=Depends(current_user)
):
    lock(db)
    meal = db.get(Meal, str(meal_id))
    own = db.get(Attendance, (str(meal_id), user.id))
    if meal is None or own is None or own.confirmed_at is None or ticket(db, meal, user.id) is None:
        raise HTTPException(404, "Meal memory unavailable")
    consent = db.get(TicketConsent, (meal.id, user.id))
    if consent is None:
        consent = TicketConsent(meal_id=meal.id, user_id=user.id)
        db.add(consent)
    consent.public = data.public
    db.commit()
    return ticket(db, meal, user.id)


def require_group(db, identifier, user_id):
    row = require_conversation(db, identifier, user_id)
    if row.kind != "group":
        raise HTTPException(404, "Table unavailable")
    return row


def present_board(db, identifier, viewer):
    row = db.get(TableBoard, identifier)
    people = {m.user_id for m in members(db, identifier)}
    own = next(m for m in members(db, identifier) if m.user_id == viewer)
    suggestions = []
    for suggestion in db.scalars(
        select(TableSuggestion)
        .where(TableSuggestion.conversation_id == identifier)
        .order_by(TableSuggestion.created_at.desc(), TableSuggestion.id)
        .limit(100)
    ):
        if blocked(db, viewer, suggestion.user_id):
            continue
        source = "dishes" if suggestion.kind == "dish" else "shops"
        item = next(
            (r for r in matching_catalog(db)[source] if r["id"] == suggestion.reference_id), None
        )
        voters = (
            set(
                db.scalars(
                    select(TableVote.user_id).where(TableVote.suggestion_id == suggestion.id)
                )
            )
            & people
        )
        voters = {p for p in voters if not blocked(db, viewer, p)}
        suggestions.append(
            {
                "id": suggestion.id,
                "kind": suggestion.kind,
                "item": item,
                "note": suggestion.note,
                "proposer": account_name(db, suggestion.user_id),
                "votes": len(voters),
                "voted": viewer in voters,
                "can_remove": suggestion.user_id == viewer or own.role in ("owner", "admin"),
            }
        )
    suggestions.sort(key=lambda s: -s["votes"])
    return {
        "description": row.description if row else "",
        "signature_dish_id": row.signature_dish_id if row else None,
        "suggestions": suggestions,
    }


@router.get("/together/groups/{identifier}/table", response_model=GroupTableResponse)
def group_table(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    require_group(db, identifier, user.id)
    return present_board(db, identifier, user.id)


class BoardInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    description: str = Field(default="", max_length=240)
    signature_dish_id: int | None = None


@router.put("/together/groups/{identifier}/table", response_model=GroupTableResponse)
def update_table(identifier: str, data: BoardInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    require_group(db, identifier, user.id)
    own = next(m for m in members(db, identifier) if m.user_id == user.id)
    if own.role not in ("owner", "admin"):
        raise HTTPException(403, "Only the owner or an admin can edit the table")
    if data.signature_dish_id is not None:
        catalog_item(db, "dish", data.signature_dish_id)
    row = db.get(TableBoard, identifier)
    if row is None:
        row = TableBoard(conversation_id=identifier)
        db.add(row)
    row.description, row.signature_dish_id = data.description, data.signature_dish_id
    db.commit()
    return present_board(db, identifier, user.id)


class SuggestionInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    client_key: str = Field(min_length=8, max_length=64)
    kind: Literal["dish", "shop"]
    reference_id: int = Field(ge=1)
    note: str = Field(default="", max_length=240)


@router.post("/together/groups/{identifier}/table/suggestions", response_model=GroupTableResponse)
def suggest(identifier: str, data: SuggestionInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    require_group(db, identifier, user.id)
    existing = db.scalar(
        select(TableSuggestion).where(
            TableSuggestion.conversation_id == identifier,
            TableSuggestion.user_id == user.id,
            TableSuggestion.client_key == data.client_key,
        )
    )
    if existing is None:
        catalog_item(db, data.kind, data.reference_id)
        # A bounded board stays useful and avoids unlimited accidental duplicate proposals.
        rows = list(
            db.scalars(
                select(TableSuggestion.id).where(TableSuggestion.conversation_id == identifier)
            )
        )
        if len(rows) >= 100:
            raise HTTPException(409, "This table is full. Remove a suggestion before adding more.")
        db.add(
            TableSuggestion(
                id=str(uuid.uuid4()),
                conversation_id=identifier,
                user_id=user.id,
                client_key=data.client_key,
                kind=data.kind,
                reference_id=data.reference_id,
                note=data.note,
                created_at=int(time.time()),
            )
        )
    db.commit()
    return present_board(db, identifier, user.id)


class VoteInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    voted: bool


@router.put("/together/groups/{identifier}/table/suggestions/{suggestion_id}/vote",
            response_model=GroupTableResponse)
def vote(
    identifier: str,
    suggestion_id: str,
    data: VoteInput,
    db=Depends(get_db),
    user=Depends(current_user),
):
    lock(db)
    require_group(db, identifier, user.id)
    suggestion = db.get(TableSuggestion, suggestion_id)
    if (
        suggestion is None
        or suggestion.conversation_id != identifier
        or blocked(db, user.id, suggestion.user_id)
    ):
        raise HTTPException(404, "Suggestion unavailable")
    row = db.get(TableVote, (suggestion_id, user.id))
    if data.voted and row is None:
        db.add(TableVote(suggestion_id=suggestion_id, user_id=user.id))
    elif not data.voted and row is not None:
        db.delete(row)
    db.commit()
    return present_board(db, identifier, user.id)


@router.delete("/together/groups/{identifier}/table/suggestions/{suggestion_id}",
               response_model=GroupTableResponse)
def remove_suggestion(
    identifier: str, suggestion_id: str, db=Depends(get_db), user=Depends(current_user)
):
    lock(db)
    require_group(db, identifier, user.id)
    suggestion = db.get(TableSuggestion, suggestion_id)
    if suggestion is None or suggestion.conversation_id != identifier:
        raise HTTPException(404, "Suggestion unavailable")
    own = next(m for m in members(db, identifier) if m.user_id == user.id)
    if suggestion.user_id != user.id and own.role not in ("owner", "admin"):
        raise HTTPException(403, "Only the proposer, owner or admin can remove a suggestion")
    for row in db.scalars(select(TableVote).where(TableVote.suggestion_id == suggestion_id)):
        db.delete(row)
    db.flush()
    db.delete(suggestion)
    db.commit()
    return present_board(db, identifier, user.id)
