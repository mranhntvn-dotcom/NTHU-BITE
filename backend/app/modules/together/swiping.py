"""Explicit dating consent and atomic reciprocal swipes, independent of Social follows."""

import time
import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import delete, or_, select

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.interface import account_by_id
from app.modules.food.interface import matching_catalog
from app.modules.notifications.interface import emit
from app.modules.social.interface import are_friends, blocked, pair_key
from app.modules.together.community_models import (
    Activity,
    CandidateDeck,
    Conversation,
    Discovery,
    MatchConnection,
    MatchingProfile,
    Meal,
    Member,
    Swipe,
    SwipePair,
)
from app.modules.together.community_schemas import ConversationResponse, MatchingCardResponse
from app.modules.together.matching import age_of, card, common_preferences, lock, mutual_filters
from app.modules.together.ranking import VERSION, diverse_order

router = APIRouter(prefix="/together/matching", tags=["swipe matching"])
DECK_SECONDS = 900


class DiscoverySettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    meal_slots: list[Annotated[int, Field(strict=True, ge=0, le=20)]] = Field(
        default_factory=list, max_length=21
    )
    budget: (
        tuple[
            Annotated[int, Field(strict=True, ge=0, le=10000)],
            Annotated[int, Field(strict=True, ge=0, le=10000)],
        ]
        | None
    ) = None
    intent: Literal["open", "long_term", "casual"] = "open"

    @model_validator(mode="after")
    def validate_settings(self):
        self.meal_slots = sorted(set(self.meal_slots))
        if self.budget and self.budget[0] > self.budget[1]:
            raise ValueError("Minimum meal budget must not exceed maximum")
        return self


class DiscoveryInput(DiscoverySettings):
    enabled: bool = Field(strict=True)


class DiscoveryResponse(DiscoveryInput):
    consented_at: int | None = None


class CandidateResponse(MatchingCardResponse):
    common: list[str]


class CandidatePage(BaseModel):
    items: list[CandidateResponse]
    next_cursor: str | None
    ranking_version: str


class SwipeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target_id: uuid.UUID
    decision: Literal["like", "pass"]
    client_key: str = Field(min_length=8, max_length=64)


class SwipeResponse(BaseModel):
    status: Literal["saved", "matched"]
    conversation_id: str | None = None


class MatchPage(BaseModel):
    items: list[ConversationResponse]
    next_cursor: str | None


def defaults():
    return DiscoverySettings().model_dump(mode="json")


def discovery_ready(db, identifier):
    consent = db.get(Discovery, identifier)
    profile = db.get(MatchingProfile, identifier)
    return bool(consent and consent.enabled and profile and 18 <= age_of(profile) <= 100)


def pair_record(db, first, second):
    return db.get(SwipePair, tuple(sorted((first, second))))


def eligible(db, first, second):
    if (
        first == second
        or not discovery_ready(db, first)
        or not discovery_ready(db, second)
        or account_by_id(db, second) is None
        or blocked(db, first, second)
        or are_friends(db, first, second)
        or pair_record(db, first, second)
    ):
        return False
    return mutual_filters(db.get(MatchingProfile, first), db.get(MatchingProfile, second))


def candidate_photo_allowed(db, viewer, target):
    # A match's media uses conversation authorization separately, including while paused.
    return eligible(db, viewer, target)


@router.get("/discovery", response_model=DiscoveryResponse)
def own_discovery(db=Depends(get_db), user=Depends(current_user)):
    row = db.get(Discovery, user.id)
    return (
        {"enabled": row.enabled, **row.settings, "consented_at": row.consented_at}
        if row
        else {
            "enabled": False,
            **defaults(),
            "consented_at": None,
        }
    )


@router.put("/discovery", response_model=DiscoveryResponse)
def update_discovery(data: DiscoveryInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    if data.enabled:
        profile = db.get(MatchingProfile, user.id)
        if profile is None or not 18 <= age_of(profile) <= 100:
            raise HTTPException(422, "Save an adult matching profile before enabling discovery")
    row = db.get(Discovery, user.id)
    if row is None:
        row = Discovery(user_id=user.id, consented_at=int(time.time()))
        db.add(row)
    row.enabled = data.enabled
    row.settings = data.model_dump(mode="json", exclude={"enabled"})
    db.execute(delete(CandidateDeck).where(CandidateDeck.user_id == user.id))
    db.commit()
    return own_discovery(db, user)


@router.get("/candidates", response_model=CandidatePage)
def candidates(
    cursor: str | None = Query(None, max_length=60),
    limit: int = Query(10, ge=1, le=20),
    db=Depends(get_db),
    user=Depends(current_user),
):
    lock(db)
    now = int(time.time())
    if not discovery_ready(db, user.id):
        raise HTTPException(409, "Enable dating discovery before browsing")
    db.execute(delete(CandidateDeck).where(CandidateDeck.created_at <= now - DECK_SECONDS))
    position = 0
    if cursor:
        try:
            identifier, offset = cursor.split(":")
            uuid.UUID(identifier)
            position = int(offset)
            if position < 0:
                raise ValueError
        except ValueError:
            raise HTTPException(422, "Invalid candidate cursor") from None
        deck = db.get(CandidateDeck, identifier)
        if deck is None or deck.user_id != user.id or position > len(deck.candidates):
            raise HTTPException(410, "This deck expired. Refresh to see current profiles")
    else:
        decided = set(db.scalars(select(Swipe.target_id).where(Swipe.actor_id == user.id)))
        pool = []
        for profile in db.scalars(
            select(MatchingProfile)
            .join(Discovery, Discovery.user_id == MatchingProfile.user_id)
            .where(
                Discovery.enabled.is_(True),
                MatchingProfile.user_id != user.id,
            )
        ):
            if profile.user_id not in decided and eligible(db, user.id, profile.user_id):
                pool.append(
                    (
                        profile.user_id,
                        profile.preferences,
                        db.get(Discovery, profile.user_id).settings,
                    )
                )
        own = db.get(MatchingProfile, user.id)
        ordered = diverse_order(
            (own.preferences, db.get(Discovery, user.id).settings), pool, matching_catalog(db)
        )
        # Bound retained snapshots per user. An explicit refresh replaces old decks.
        db.execute(delete(CandidateDeck).where(CandidateDeck.user_id == user.id))
        deck = CandidateDeck(
            id=str(uuid.uuid4()), user_id=user.id, candidates=ordered, created_at=now
        )
        db.add(deck)
    items = []
    own = db.get(MatchingProfile, user.id)
    while position < len(deck.candidates) and len(items) < limit:
        target = deck.candidates[position]
        position += 1
        if eligible(db, user.id, target) and db.get(Swipe, (user.id, target)) is None:
            other = db.get(MatchingProfile, target)
            items.append(
                {
                    **card(db, target),
                    "common": common_preferences(
                        db,
                        own.preferences,
                        other.preferences,
                    ),
                }
            )
    next_cursor = f"{deck.id}:{position}" if position < len(deck.candidates) else None
    db.commit()
    return {"items": items, "next_cursor": next_cursor, "ranking_version": VERSION}


@router.post("/swipes", response_model=SwipeResponse)
def swipe(data: SwipeInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    target, now = str(data.target_id), int(time.time())
    previous_key = db.scalar(
        select(Swipe).where(
            Swipe.actor_id == user.id,
            Swipe.client_key == data.client_key,
        )
    )
    if previous_key and (
        previous_key.target_id != target or previous_key.decision != data.decision
    ):
        raise HTTPException(409, "This request key was used for another decision")
    previous = db.get(Swipe, (user.id, target))
    if previous:
        if previous.decision != data.decision:
            raise HTTPException(409, "This profile already has a saved decision")
        pair = pair_record(db, user.id, target)
        if pair and pair.ended_at is None:
            from app.modules.together.interface import can_message

            connection = db.get(MatchConnection, pair.connection_id)
            if can_message(db, user.id, db.get(Conversation, connection.conversation_id)):
                return {"status": "matched", "conversation_id": connection.conversation_id}
        return {"status": "saved"}
    if not eligible(db, user.id, target):
        raise HTTPException(404, "This profile is no longer available")
    db.add(
        Swipe(
            actor_id=user.id,
            target_id=target,
            decision=data.decision,
            client_key=data.client_key,
            created_at=now,
            invalidated=False,
        )
    )
    reverse = db.get(Swipe, (target, user.id))
    result = {"status": "saved"}
    if (
        data.decision == "like"
        and reverse
        and reverse.decision == "like"
        and not reverse.invalidated
    ):
        first, second = sorted((user.id, target))
        conversation = Conversation(
            id=str(uuid.uuid4()),
            kind="direct",
            owner_id=user.id,
            pair_key=pair_key(first, second),
            status="active",
            created_at=now,
        )
        db.add(conversation)
        db.flush()
        connection = MatchConnection(
            id=str(uuid.uuid4()),
            first_id=first,
            second_id=second,
            conversation_id=conversation.id,
            status="active",
            created_at=now,
            common=common_preferences(
                db,
                db.get(MatchingProfile, first).preferences,
                db.get(MatchingProfile, second).preferences,
            ),
        )
        db.add(connection)
        db.flush()
        db.add(SwipePair(first_id=first, second_id=second, connection_id=connection.id))
        for identifier in (first, second):
            db.add(
                Member(
                    conversation_id=conversation.id,
                    user_id=identifier,
                    role="member",
                    joined_at=now,
                )
            )
        emit(db, first, second, "match", "conversation", conversation.id)
        emit(db, second, first, "match", "conversation", conversation.id)
        result = {"status": "matched", "conversation_id": conversation.id}
    db.commit()
    return result


@router.get("/matches", response_model=MatchPage)
def matches(
    cursor: str | None = Query(None, max_length=36),
    limit: int = Query(20, ge=1, le=50),
    db=Depends(get_db),
    user=Depends(current_user),
):
    from app.modules.together.community import present_conversation
    from app.modules.together.interface import can_message

    query = (
        select(SwipePair)
        .join(MatchConnection)
        .where(
            or_(SwipePair.first_id == user.id, SwipePair.second_id == user.id),
            SwipePair.ended_at.is_(None),
            MatchConnection.status.in_(["active", "friends"]),
        )
    )
    if cursor:
        query = query.where(SwipePair.connection_id < cursor)
    rows = list(db.scalars(query.order_by(SwipePair.connection_id.desc()).limit(limit + 1)))
    items = []
    for pair in rows[:limit]:
        connection = db.get(MatchConnection, pair.connection_id)
        conversation = db.get(Conversation, connection.conversation_id)
        if can_message(db, user.id, conversation):
            items.append(present_conversation(db, conversation, user.id))
    return {
        "items": items,
        "next_cursor": rows[limit - 1].connection_id if len(rows) > limit else None,
    }


@router.post("/matches/{identifier}/unmatch", response_model=SwipeResponse)
def unmatch(identifier: uuid.UUID, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    connection = db.get(MatchConnection, str(identifier))
    if connection is None or user.id not in (connection.first_id, connection.second_id):
        raise HTTPException(404, "Match unavailable")
    pair = pair_record(db, connection.first_id, connection.second_id)
    if pair is None or pair.connection_id != connection.id:
        raise HTTPException(404, "Match unavailable")
    if pair.ended_at is None:
        now = int(time.time())
        pair.ended_at = now
        connection.status = "ended"
        db.get(Conversation, connection.conversation_id).status = "closed"
        for meal in db.scalars(
            select(Meal).where(
                Meal.conversation_id == connection.conversation_id,
                Meal.status.in_(["pending", "confirmed"]),
            )
        ):
            meal.status = "cancelled"
        for activity in db.scalars(
            select(Activity).where(
                Activity.conversation_id == connection.conversation_id,
                Activity.status == "active",
            )
        ):
            activity.status = "cancelled"
    db.commit()
    return {"status": "saved"}
