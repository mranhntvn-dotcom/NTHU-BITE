"""Authenticated conversation, friend-group and Bibi REST operations."""

import json
import time
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import delete, func, select

from app.core.database import get_db
from app.core.image_policy import MAX_IMAGE_BASE64_CHARS
from app.core.media import delete_image, media_path, save_image
from app.core.security import current_user
from app.modules.auth.interface import account_name, visible_avatar_path
from app.modules.food.interface import matching_catalog
from app.modules.notifications.interface import emit
from app.modules.social.interface import (
    are_friends,
    blocked,
    can_discover,
    pair_key,
    unblocked_expression,
)
from app.modules.together.community_models import (
    Activity,
    ActivityAnswer,
    Conversation,
    GroupInvitation,
    GroupPhoto,
    GroupStreak,
    MatchConnection,
    Member,
    Message,
    MessageRequest,
    SwipePair,
)
from app.modules.together.community_schemas import (
    ActivityResponse,
    ConversationResponse,
    GroupInvitationResponse,
    ManagedInvitationResponse,
    MessagePageResponse,
    MessageResponse,
    StatusResponse,
)
from app.modules.together.interface import can_invite_to_group, can_message, leave_membership
from app.modules.together.matching import card, lock
from app.modules.together.party_models import Party
from app.modules.together.policy import continuity

router = APIRouter(prefix="/together", tags=["conversations"])


TABLE_CHAT_GRACE = 7200  # a table chat lives until check-in closes, two hours after the meal


def expire_table_chats(db):
    """Delete the messages of table chats whose meal ended (or was cancelled) and close them.

    Runs lazily before chat reads and writes, so no scheduler is needed. Returns True when it
    changed anything; the caller's transaction commits it.
    """
    now = int(time.time())
    rows = db.execute(
        select(Conversation, Party)
        .join(Party, Party.conversation_id == Conversation.id)
        .where(
            Conversation.status == "active",
            (Party.status == "cancelled") | (Party.scheduled_at < now - TABLE_CHAT_GRACE),
        )
    ).all()
    for conversation, _party in rows:
        activities = select(Activity.id).where(Activity.conversation_id == conversation.id)
        db.execute(delete(ActivityAnswer).where(ActivityAnswer.activity_id.in_(activities)))
        db.execute(delete(Activity).where(Activity.conversation_id == conversation.id))
        db.execute(delete(Message).where(Message.conversation_id == conversation.id))
        conversation.status = "closed"
    if rows:
        db.flush()
    return bool(rows)


def table_for(db, conversation_id):
    return db.scalar(select(Party).where(Party.conversation_id == conversation_id))


def require_conversation(db, identifier, viewer):
    if expire_table_chats(db):
        db.commit()
    row = db.get(Conversation, identifier)
    if row is not None and row.status == "closed" and table_for(db, identifier) is not None:
        raise HTTPException(410, "This table chat closed after the meal")
    if not can_message(db, viewer, row):
        raise HTTPException(404, "Conversation unavailable")
    return row


def members(db, identifier):
    return list(
        db.scalars(
            select(Member)
            .where(Member.conversation_id == identifier, Member.left_at.is_(None))
            .order_by(Member.joined_at, Member.user_id)
        )
    )


def present_conversation(db, row, viewer):
    people = members(db, row.id)
    match = db.scalar(select(MatchConnection).where(MatchConnection.conversation_id == row.id))
    own = db.get(Member, (row.id, viewer))
    unread = db.scalar(
        select(func.count())
        .select_from(Message)
        .where(
            Message.conversation_id == row.id,
            Message.id > own.last_read_id,
            Message.sender_id != viewer,
            unblocked_expression(viewer, Message.sender_id),
        )
    )
    partner = next((m.user_id for m in people if m.user_id != viewer), None)
    streak = db.get(GroupStreak, row.id) if row.kind == "group" else None
    photo = db.get(GroupPhoto, row.id) if row.kind == "group" else None
    photo_path = (
        f"/together/groups/{row.id}/image"
        if photo and not blocked(db, viewer, photo.owner_id)
        else None
    )
    request = db.get(MessageRequest, row.id)
    table = table_for(db, row.id)
    last = db.scalar(
        select(Message)
        .where(Message.conversation_id == row.id, unblocked_expression(viewer, Message.sender_id))
        .order_by(Message.id.desc())
        .limit(1)
    )
    return {
        "request": {"status": request.status, "from_me": request.requester_id == viewer}
        if request is not None and request.status != "accepted"
        else None,
        "table_id": table.id if table else None,
        "last_read_id": own.last_read_id if own else 0,
        "expires_at": table.scheduled_at + TABLE_CHAT_GRACE if table else None,
        "last_message": {
            "text": last.text,
            "kind": last.kind,
            "mine": last.sender_id == viewer,
            "created_at": last.created_at,
        }
        if last
        else None,
        "id": row.id,
        "swipe_match_id": match.id if match and db.get(
            SwipePair, (match.first_id, match.second_id)
        ) else None,
        "photo_path": photo_path,
        "kind": row.kind,
        "name": row.name if row.kind == "group" else account_name(db, partner),
        "owner_id": row.owner_id,
        "members": [
            {"user_id": m.user_id, "display_name": account_name(db, m.user_id), "role": m.role,
             "avatar_path": visible_avatar_path(db, viewer, m.user_id)}
            for m in people
        ],
        "unread": unread,
        "matching_card": card(db, partner) if match and partner else None,
        "common": match.common if match else [],
        "connection_status": match.status if match else "friends",
        "streak": {
            "count": streak.count
            if continuity(streak.last_credit_at, int(time.time())) == "active"
            else 0,
            "state": continuity(streak.last_credit_at, int(time.time())),
            "last_credit_at": streak.last_credit_at,
        }
        if streak
        else None,
    }


@router.get("/conversations", response_model=list[ConversationResponse])
def conversations(
    db=Depends(get_db), user=Depends(current_user), offset: int = Query(0, ge=0, le=100000)
):
    if expire_table_chats(db):
        db.commit()
    rows = db.scalars(
        select(Conversation)
        .join(Member, Member.conversation_id == Conversation.id)
        .where(Member.user_id == user.id, Member.left_at.is_(None), Conversation.status == "active")
        .order_by(Conversation.created_at.desc(), Conversation.id)
        .offset(offset)
        .limit(50)
    )
    return [present_conversation(db, row, user.id) for row in rows if can_message(db, user.id, row)]


@router.get("/conversations/unread")
def unread_total(db=Depends(get_db), user=Depends(current_user)):
    """Unread messages across chats and pending incoming requests, for the Chat badge."""
    if expire_table_chats(db):
        db.commit()
    total = requests = 0
    rows = db.scalars(
        select(Conversation)
        .join(Member, Member.conversation_id == Conversation.id)
        .where(Member.user_id == user.id, Member.left_at.is_(None), Conversation.status == "active")
    )
    for row in rows:
        if not can_message(db, user.id, row):
            continue
        own = db.get(Member, (row.id, user.id))
        total += db.scalar(
            select(func.count())
            .select_from(Message)
            .where(
                Message.conversation_id == row.id,
                Message.id > own.last_read_id,
                Message.sender_id != user.id,
                unblocked_expression(user.id, Message.sender_id),
            )
        ) or 0
        request = db.get(MessageRequest, row.id)
        if request is not None and request.status == "pending" and request.recipient_id == user.id:
            requests += 1
    return {"messages": total, "requests": requests}


@router.get("/people/recent")
def recent_tablemates(
    days: int = Query(14, ge=1, le=60), db=Depends(get_db), user=Depends(current_user)
):
    """People who sat at a table with you recently (or will today), newest table first.

    Both people were members of the same table, so nothing new is revealed; blocks hide them.
    """
    now = int(time.time())
    mine = select(Member.conversation_id).where(Member.user_id == user.id)
    parties = db.scalars(
        select(Party)
        .where(
            Party.conversation_id.in_(mine),
            Party.status == "open",
            Party.scheduled_at >= now - days * 86400,
            Party.scheduled_at <= now + 86400,
        )
        .order_by(Party.scheduled_at.desc())
    )
    seen, people = set(), []
    for party in parties:
        others = db.scalars(
            select(Member.user_id).where(
                Member.conversation_id == party.conversation_id, Member.user_id != user.id
            )
        )
        for other in others:
            if other in seen or blocked(db, user.id, other):
                continue
            seen.add(other)
            people.append(
                {
                    "user_id": other,
                    "display_name": account_name(db, other),
                    "avatar_path": visible_avatar_path(db, user.id, other),
                    "friend": are_friends(db, user.id, other),
                    "table_title": party.title,
                    "scheduled_at": party.scheduled_at,
                }
            )
    return people[:30]


class DirectInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_id: uuid.UUID


@router.post("/conversations/direct", response_model=ConversationResponse)
def direct(data: DirectInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    target, now = str(data.user_id), int(time.time())
    if target == user.id:
        raise HTTPException(422, "Choose another person")
    friends = are_friends(db, user.id, target)
    # Anyone discoverable may ask; blocks and hidden accounts look the same as a missing person.
    if not friends and (blocked(db, user.id, target) or not can_discover(db, user.id, target)):
        raise HTTPException(404, "Connection unavailable")
    row = db.scalar(
        select(Conversation)
        .where(Conversation.pair_key == pair_key(user.id, target), Conversation.status == "active")
        .order_by(Conversation.created_at.desc())
    )
    if row is None and not friends:
        declined = db.scalar(
            select(MessageRequest.conversation_id).where(
                MessageRequest.requester_id == user.id,
                MessageRequest.recipient_id == target,
                MessageRequest.status == "declined",
            )
        )
        if declined:
            raise HTTPException(409, "Your earlier message request was declined")
    if row is None:
        row = Conversation(
            id=str(uuid.uuid4()),
            kind="direct",
            name="",
            owner_id=user.id,
            pair_key=pair_key(user.id, target),
            status="active",
            created_at=now,
        )
        db.add(row)
        db.flush()
        for identifier in (user.id, target):
            db.add(Member(conversation_id=row.id, user_id=identifier, role="member", joined_at=now))
        if not friends:
            db.add(MessageRequest(conversation_id=row.id, requester_id=user.id,
                                  recipient_id=target, status="pending", created_at=now))
    elif not can_message(db, user.id, row):
        raise HTTPException(404, "Connection unavailable")
    db.commit()
    return present_conversation(db, row, user.id)


@router.post("/conversations/{identifier}/request/{action}", response_model=ConversationResponse)
def answer_request(
    identifier: str,
    action: Literal["accept", "decline"],
    db=Depends(get_db),
    user=Depends(current_user),
):
    """Only the recipient answers. Declining deletes the request's messages and closes it."""
    lock(db)
    row = require_conversation(db, identifier, user.id)
    request = db.get(MessageRequest, identifier)
    if request is None or request.recipient_id != user.id or request.status != "pending":
        raise HTTPException(404, "Request unavailable")
    if action == "accept":
        request.status = "accepted"
        emit(db, request.requester_id, user.id, "message_accepted", "conversation", identifier)
        db.commit()
        return present_conversation(db, row, user.id)
    request.status = "declined"
    db.execute(delete(Message).where(Message.conversation_id == identifier))
    row.status = "closed"
    db.commit()
    return {
        **present_conversation(db, row, user.id),
        "request": {"status": "declined", "from_me": False},
    }


@router.get("/conversations/{identifier}", response_model=ConversationResponse)
def conversation(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    return present_conversation(db, require_conversation(db, identifier, user.id), user.id)


class SendInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    client_key: str = Field(min_length=8, max_length=64)
    kind: Literal["text", "dish", "shop"] = "text"
    text: str = Field(default="", max_length=2000)
    reference_id: int | None = Field(default=None, ge=1)

    @field_validator("text")
    @classmethod
    def trim(cls, value):
        return value.strip()


def present_message(db, row, viewer):
    if blocked(db, viewer, row.sender_id):
        return {
            "id": row.id,
            "kind": "unavailable",
            "text": "Message unavailable",
            "sender_id": None,
            "sender_name": "Former member",
            "reference_id": None,
            "client_key": None,
            "created_at": row.created_at,
        }
    return {
        "id": row.id,
        "kind": row.kind,
        "text": row.text,
        "sender_id": row.sender_id,
        "sender_name": "Bibi · Bite Buddy"
        if row.kind == "bibi"
        else account_name(db, row.sender_id),
        "reference_id": row.reference_id,
        "client_key": row.client_key if row.sender_id == viewer else None,
        "created_at": row.created_at,
    }


@router.get("/conversations/{identifier}/messages", response_model=MessagePageResponse)
def messages(
    identifier: str,
    before: int | None = Query(None, gt=0),
    after: int = Query(0, ge=0),
    limit: int = Query(40, ge=1, le=100),
    db=Depends(get_db),
    user=Depends(current_user),
):
    if after > 2**63 - 1 or (before is not None and before > 2**63 - 1):
        raise HTTPException(422, "Invalid message cursor")
    require_conversation(db, identifier, user.id)
    query = select(Message).where(Message.conversation_id == identifier, Message.id > after)
    if before:
        query = query.where(Message.id < before)
    rows = list(db.scalars(query.order_by(Message.id.desc()).limit(limit + 1)))
    more = len(rows) > limit
    rows = rows[:limit]
    return {
        "items": [present_message(db, row, user.id) for row in reversed(rows)],
        "next_cursor": rows[-1].id if more else None,
    }


@router.post("/conversations/{identifier}/messages", response_model=MessageResponse)
def send(identifier: str, data: SendInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    require_conversation(db, identifier, user.id)
    request = db.get(MessageRequest, identifier)
    first_request = False
    if request is not None and request.status == "pending":
        if request.recipient_id == user.id:
            request.status = "accepted"  # replying accepts the request
        else:
            sent = db.scalar(
                select(func.count()).select_from(Message).where(
                    Message.conversation_id == identifier, Message.sender_id == user.id
                )
            )
            if sent and not db.scalar(
                select(Message.id).where(
                    Message.conversation_id == identifier,
                    Message.sender_id == user.id,
                    Message.client_key == data.client_key,
                )
            ):
                raise HTTPException(409, "Wait until they accept your message request")
            first_request = not sent
    text = data.text
    if data.kind == "text":
        if not text or data.reference_id is not None:
            raise HTTPException(422, "Write a message")
    else:
        catalog = matching_catalog(db)
        selected = next(
            (
                r
                for r in catalog["dishes" if data.kind == "dish" else "shops"]
                if r["id"] == data.reference_id
            ),
            None,
        )
        if selected is None:
            raise HTTPException(422, "Food reference unavailable")
        text = data.text or selected["name"]
    existing = db.scalar(
        select(Message).where(
            Message.conversation_id == identifier,
            Message.sender_id == user.id,
            Message.client_key == data.client_key,
        )
    )
    if existing:
        if (existing.kind, existing.text, existing.reference_id) != (
            data.kind,
            text,
            str(data.reference_id) if data.reference_id else None,
        ):
            raise HTTPException(409, "This send key was already used")
        return present_message(db, existing, user.id)
    row = Message(
        conversation_id=identifier,
        sender_id=user.id,
        client_key=data.client_key,
        kind=data.kind,
        text=text,
        reference_id=str(data.reference_id) if data.reference_id else None,
        created_at=int(time.time()),
    )
    db.add(row)
    db.flush()
    for member in members(db, identifier):
        emit(db, member.user_id, user.id, "message_request" if first_request else "message",
             "conversation", identifier)
    db.commit()
    return present_message(db, row, user.id)


class ReadInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message_id: int = Field(ge=0)


@router.post("/conversations/{identifier}/read", response_model=ConversationResponse)
def read(identifier: str, data: ReadInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    row = require_conversation(db, identifier, user.id)
    maximum = (
        db.scalar(select(func.max(Message.id)).where(Message.conversation_id == identifier)) or 0
    )
    member = db.get(Member, (identifier, user.id))
    member.last_read_id = max(member.last_read_id, min(data.message_id, maximum))
    db.commit()
    return present_conversation(db, row, user.id)


class GroupInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(default="", max_length=60)
    photo_base64: str | None = Field(default=None, min_length=4, max_length=MAX_IMAGE_BASE64_CHARS)
    friends: list[uuid.UUID] = Field(default_factory=list, max_length=30)
    client_key: str = Field(min_length=8, max_length=64)


class InviteInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_id: uuid.UUID


def invite_member(db, conversation, inviter, target):
    if db.scalar(select(Party.id).where(Party.conversation_id == conversation.id)):
        raise HTTPException(409, "Use the Table lobby to join this meal party")
    if not can_invite_to_group(db, inviter, target, conversation):
        raise HTTPException(404, "Invitation unavailable")
    existing_member = db.get(Member, (conversation.id, target))
    if existing_member and existing_member.left_at is None:
        return
    row = db.get(GroupInvitation, (conversation.id, target))
    now = int(time.time())
    if row and row.status == "pending" and row.expires_at > now:
        return
    if row and now - row.created_at < 3600:
        raise HTTPException(429, "Wait before inviting again")
    if row is None:
        row = GroupInvitation(conversation_id=conversation.id, user_id=target)
        db.add(row)
    row.inviter_id, row.status, row.created_at, row.expires_at = (
        inviter,
        "pending",
        now,
        now + 604800,
    )
    emit(db, target, inviter, "group_invite", "group", conversation.id)


@router.post("/groups", response_model=ConversationResponse)
def create_group(data: GroupInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    # UUID5 provides retry identity scoped to creator; no duplicate group on retry.
    identifier = str(uuid.uuid5(uuid.NAMESPACE_URL, user.id + "/group/" + data.client_key))
    row = db.get(Conversation, identifier)
    if row:
        return present_conversation(db, require_conversation(db, identifier, user.id), user.id)
    row = Conversation(
        id=identifier,
        kind="group",
        name=data.name.strip() or "Meal buddies",
        owner_id=user.id,
        status="active",
        created_at=int(time.time()),
    )
    db.add(row)
    db.flush()
    db.add(
        Member(conversation_id=row.id, user_id=user.id, role="owner", joined_at=int(time.time()))
    )
    db.flush()
    for target in sorted(set(map(str, data.friends))):
        invite_member(db, row, user.id, target)
    photo_key = save_image(data.photo_base64) if data.photo_base64 else None
    if photo_key:
        db.add(GroupPhoto(conversation_id=row.id, owner_id=user.id, media_key=photo_key))
    try:
        db.commit()
    except Exception:
        db.rollback()
        if photo_key:
            delete_image(photo_key)
        raise
    return present_conversation(db, row, user.id)


@router.get("/groups/{identifier}/image")
def group_photo(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    from fastapi import Response

    row = require_conversation(db, identifier, user.id)
    photo = db.get(GroupPhoto, identifier)
    if row.kind != "group" or photo is None or blocked(db, user.id, photo.owner_id):
        raise HTTPException(404, "Photo unavailable")
    try:
        return Response(media_path(photo.media_key).read_bytes(), media_type="image/jpeg")
    except OSError:
        raise HTTPException(404, "Photo unavailable") from None


@router.get("/groups/{identifier}/invitations", response_model=list[ManagedInvitationResponse])
def managed_invitations(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    row = require_conversation(db, identifier, user.id)
    own = db.get(Member, (identifier, user.id))
    if row.kind != "group" or own.role not in ("owner", "admin"):
        raise HTTPException(403, "Group management unavailable")
    return [
        {
            "user_id": r.user_id,
            "display_name": account_name(db, r.user_id),
            "status": r.status,
            "expires_at": r.expires_at,
        }
        for r in db.scalars(
            select(GroupInvitation).where(
                GroupInvitation.conversation_id == identifier, GroupInvitation.status == "pending"
            )
        )
        if not blocked(db, user.id, r.user_id)
    ]


@router.post("/groups/{identifier}/invitations", response_model=StatusResponse)
def invite_group(
    identifier: str, data: InviteInput, db=Depends(get_db), user=Depends(current_user)
):
    lock(db)
    row = require_conversation(db, identifier, user.id)
    if row.kind != "group":
        raise HTTPException(404, "Group unavailable")
    invite_member(db, row, user.id, str(data.user_id))
    db.commit()
    return {"status": "pending"}


@router.get("/group-invitations", response_model=list[GroupInvitationResponse])
def group_invitations(db=Depends(get_db), user=Depends(current_user)):
    result = []
    for row in db.scalars(
        select(GroupInvitation).where(
            GroupInvitation.user_id == user.id,
            GroupInvitation.status == "pending",
            GroupInvitation.expires_at > int(time.time()),
        )
    ):
        group = db.get(Conversation, row.conversation_id)
        inviter = db.get(Member, (row.conversation_id, row.inviter_id))
        if (
            group
            and group.status == "active"
            and inviter
            and inviter.left_at is None
            and can_invite_to_group(db, row.inviter_id, user.id, group)
        ):
            result.append(
                {
                    "id": group.id,
                    "name": group.name,
                    "inviter_name": account_name(db, row.inviter_id),
                }
            )
    return result


@router.post("/groups/{identifier}/invitations/{action}", response_model=StatusResponse)
def resolve_group(
    identifier: str,
    action: Literal["accept", "decline", "cancel"],
    target: uuid.UUID | None = None,
    db=Depends(get_db),
    user=Depends(current_user),
):
    lock(db)
    invite = db.get(GroupInvitation, (identifier, str(target) if action == "cancel" else user.id))
    row = db.get(Conversation, identifier)
    if invite is None or row is None or row.status != "active":
        raise HTTPException(404, "Invitation unavailable")
    if action == "cancel":
        require_conversation(db, identifier, user.id)
        if invite.inviter_id != user.id and db.get(Member, (identifier, user.id)).role not in (
            "owner",
            "admin",
        ):
            raise HTTPException(404, "Invitation unavailable")
    else:
        inviter = db.get(Member, (identifier, invite.inviter_id))
        if (
            not inviter
            or inviter.left_at is not None
            or not can_invite_to_group(db, invite.inviter_id, user.id, row)
            or invite.expires_at <= int(time.time())
        ):
            raise HTTPException(404, "Invitation unavailable")
    status = {"accept": "accepted", "decline": "declined", "cancel": "cancelled"}[action]
    if invite.status != "pending":
        if invite.status == status:
            return {"status": status}
        raise HTTPException(409, "Invitation is no longer pending")
    invite.status = status
    if action == "accept":
        if db.scalar(select(Party.id).where(Party.conversation_id == identifier)):
            raise HTTPException(409, "Use the Table lobby to join this meal party")
        member = db.get(Member, (identifier, user.id))
        if member is None:
            member = Member(conversation_id=identifier, user_id=user.id)
            db.add(member)
        member.role, member.joined_at, member.left_at = "member", int(time.time()), None
        member.last_read_id = (
            db.scalar(select(func.max(Message.id)).where(Message.conversation_id == identifier))
            or 0
        )
    db.commit()
    return {"status": status}


@router.post("/groups/{identifier}/leave", response_model=StatusResponse)
def leave_group(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    row = require_conversation(db, identifier, user.id)
    if row.kind != "group":
        raise HTTPException(404, "Group unavailable")
    if db.scalar(select(Party.id).where(Party.conversation_id == identifier,
                                      Party.owner_id == user.id)):
        raise HTTPException(409, "The host must cancel the table instead")
    leave_membership(db, row, user.id, int(time.time()))
    db.commit()
    return {"status": "left"}


@router.delete("/groups/{identifier}/members/{target}", response_model=StatusResponse)
def remove_member(
    identifier: str, target: uuid.UUID, db=Depends(get_db), user=Depends(current_user)
):
    lock(db)
    row = require_conversation(db, identifier, user.id)
    own = db.get(Member, (identifier, user.id))
    other = db.get(Member, (identifier, str(target)))
    if (
        row.kind != "group"
        or own.role not in ("owner", "admin")
        or not other
        or other.role == "owner"
    ):
        raise HTTPException(403, "Group management unavailable")
    leave_membership(db, row, str(target), int(time.time()))
    db.commit()
    return {"status": "removed"}


class RoleInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_id: uuid.UUID
    role: Literal["owner", "admin", "member"]


@router.post("/groups/{identifier}/role", response_model=ConversationResponse)
def change_role(identifier: str, data: RoleInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    row = require_conversation(db, identifier, user.id)
    target = db.get(Member, (identifier, str(data.user_id)))
    if row.kind != "group" or row.owner_id != user.id or not target or target.left_at is not None:
        raise HTTPException(403, "Group management unavailable")
    if str(data.user_id) == user.id:
        raise HTTPException(422, "Choose another member")
    if db.scalar(select(Party.id).where(Party.conversation_id == identifier)):
        raise HTTPException(409, "Meal party hosts cannot transfer their table")
    target.role = data.role
    if data.role == "owner":
        db.get(Member, (identifier, user.id)).role = "member"
        row.owner_id = str(data.user_id)
    db.commit()
    return present_conversation(db, row, user.id)


TEMPLATES = [
    {
        "id": "choose",
        "category": "ice",
        "level": "new",
        "tag": None,
        "text": "Do you choose a place for its food, its price, or the company?",
    },
    {
        "id": "comfort",
        "category": "ice",
        "level": "new",
        "tag": None,
        "text": "What meal feels like a little reward after a long day?",
    },
    {
        "id": "adventure",
        "category": "ice",
        "level": "new",
        "tag": None,
        "text": "A familiar favorite or something you have never tried?",
    },
    {
        "id": "spicy",
        "category": "ice",
        "level": "new",
        "tag": "spicy",
        "text": "How spicy is just right for you? Bibi is bringing water.",
    },
    {
        "id": "sweet",
        "category": "ice",
        "level": "new",
        "tag": "sweet",
        "text": "If dessert could be dinner, what would you pick?",
    },
    {
        "id": "noodle",
        "category": "ice",
        "level": "new",
        "tag": None,
        "text": "Noodles or rice on a rainy day? Tell us your reason.",
    },
    {
        "id": "guess",
        "category": "play",
        "level": "new",
        "tag": None,
        "text": "Secret picks: name the food you think the other person would order.",
    },
    {
        "id": "recommend",
        "category": "play",
        "level": "familiar",
        "tag": None,
        "text": "Each pick a place from Discover and say why. Reveal together!",
    },
    {
        "id": "combo",
        "category": "play",
        "level": "new",
        "tag": None,
        "text": "Secret picks: what is your perfect main and drink combination?",
    },
    {
        "id": "budget",
        "category": "play",
        "level": "familiar",
        "tag": None,
        "text": "Each suggest your best campus meal on a small budget.",
    },
    {
        "id": "try",
        "category": "meal",
        "level": "new",
        "tag": None,
        "text": "Want to try a shared favorite? Invite to a meal whenever you feel like it.",
    },
    {
        "id": "discover",
        "category": "meal",
        "level": "familiar",
        "tag": None,
        "text": "Take turns nominating a dish or place, then make a meal invitation.",
    },
]


class ActivityInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: Literal["ice", "play", "meal"] = "ice"
    client_key: str = Field(min_length=8, max_length=64)
    template_id: Literal["secret_menu"] | None = None


class AnswerInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answer: str = Field(min_length=1, max_length=500)
    dish_id: int | None = Field(default=None, ge=1)


TEMPLATES.append({
    "id": "secret_menu", "category": "play", "level": "new", "tag": None,
    "text": "Choose a dish for the other person, and tell them why. Bibi keeps each pick "
            "secret until everyone is ready. No pressure to order it!",
})


def present_answer(db, row, secret):
    result = {"user_id": row.user_id, "display_name": account_name(db, row.user_id),
              "answer": row.answer, "dish_id": None, "dish_name": None}
    if secret:
        data = json.loads(row.answer)
        dish = next((d for d in matching_catalog(db)["dishes"] if d["id"] == data["dish_id"]), None)
        result.update(answer=data["reason"], dish_id=data["dish_id"],
                      dish_name=dish["name"] if dish else "A dish no longer on the menu")
    return result


def present_activity(db, row, viewer):
    template = next(t for t in TEMPLATES if t["id"] == row.template_id)
    expired = int(time.time()) >= row.expires_at
    status = "expired" if row.status == "active" and expired else row.status
    answers = list(db.scalars(select(ActivityAnswer).where(ActivityAnswer.activity_id == row.id)))
    visible = [a for a in answers if not blocked(db, viewer, a.user_id)]
    return {
        "id": row.id,
        "host": "Bibi · Bite Buddy",
        "template": template,
        "status": status,
        "expires_at": row.expires_at,
        "answered": any(a.user_id == viewer for a in answers),
        "answered_count": len(visible),
        "participant_count": len(row.participants),
        "answers": [
            present_answer(db, a, row.template_id == "secret_menu")
            for a in visible
        ]
        if status == "revealed"
        else [],
        "turn_user_id": next(
            (
                p
                for p in row.participants
                if not any(a.user_id == p for a in answers) and not blocked(db, viewer, p)
            ),
            None,
        )
        if status == "active"
        else None,
    }


@router.get("/conversations/{identifier}/activities", response_model=list[ActivityResponse])
def activities(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    require_conversation(db, identifier, user.id)
    rows = db.scalars(
        select(Activity)
        .where(Activity.conversation_id == identifier)
        .order_by(Activity.created_at.desc(), Activity.id)
        .limit(20)
    )
    return [present_activity(db, row, user.id) for row in rows]


@router.post("/conversations/{identifier}/activities", response_model=ActivityResponse)
def start_activity(
    identifier: str, data: ActivityInput, db=Depends(get_db), user=Depends(current_user)
):
    lock(db)
    conversation = require_conversation(db, identifier, user.id)
    old = db.scalar(
        select(Activity).where(
            Activity.conversation_id == identifier,
            Activity.creator_id == user.id,
            Activity.client_key == data.client_key,
        )
    )
    if old:
        return present_activity(db, old, user.id)
    if data.template_id is not None and data.category != "play":
        raise HTTPException(422, "Secret Menu is a play-together activity")
    previous = list(
        db.scalars(
            select(Activity)
            .where(Activity.conversation_id == identifier)
            .order_by(Activity.created_at.desc(), Activity.id)
            .limit(4)
        )
    )
    recent = {a.template_id for a in previous[:2]}
    # Same-second UUID ordering is not chronological. Cancel every active prompt,
    # including ones outside the recent-template sample, before starting another.
    for row in db.scalars(
        select(Activity).where(
            Activity.conversation_id == identifier, Activity.status == "active"
        )
    ):
        row.status = "cancelled"
    choices = [
        t for t in TEMPLATES
        if t["category"] == data.category and t["id"] not in recent and t["id"] != "secret_menu"
    ]
    if not choices:
        choices = [
            t for t in TEMPLATES if t["category"] == data.category and t["id"] != "secret_menu"
        ]
    # Prefer a matching food tag when supported, without reading conversation content.
    if conversation.kind == "direct":
        from app.modules.together.community_models import MatchingProfile

        profiles = [db.get(MatchingProfile, m.user_id) for m in members(db, identifier)]
        tags = (
            set.intersection(*(set(p.preferences.get("tags", [])) for p in profiles if p))
            if any(profiles)
            else set()
        )
        tailored = [t for t in choices if t["tag"] in tags]
        choices = tailored or choices
    import secrets

    template = (next(t for t in TEMPLATES if t["id"] == data.template_id)
                if data.template_id else secrets.choice(choices))
    now = int(time.time())
    row = Activity(
        id=str(uuid.uuid4()),
        conversation_id=identifier,
        creator_id=user.id,
        client_key=data.client_key,
        template_id=template["id"],
        participants=[m.user_id for m in members(db, identifier)],
        status="active",
        created_at=now,
        expires_at=now + 86400,
    )
    db.add(row)
    db.commit()
    return present_activity(db, row, user.id)


@router.post(
    "/conversations/{identifier}/activities/{activity_id}/answer", response_model=ActivityResponse
)
def answer_activity(
    identifier: str,
    activity_id: str,
    data: AnswerInput,
    db=Depends(get_db),
    user=Depends(current_user),
):
    lock(db)
    conversation = require_conversation(db, identifier, user.id)
    row = db.get(Activity, activity_id)
    if row is None or row.conversation_id != identifier or user.id not in row.participants:
        raise HTTPException(404, "Activity unavailable")
    existing = db.get(ActivityAnswer, (activity_id, user.id))
    if existing:
        return present_activity(db, row, user.id)
    if row.status != "active" or row.expires_at <= int(time.time()):
        raise HTTPException(409, "Activity has ended")
    if conversation.kind == "group":
        answered = set(
            db.scalars(
                select(ActivityAnswer.user_id).where(ActivityAnswer.activity_id == activity_id)
            )
        )
        next_person = next((p for p in row.participants if p not in answered), None)
        if next_person != user.id:
            raise HTTPException(409, "Wait for your turn, or skip this activity")
    if not data.answer.strip():
        raise HTTPException(422, "Write an answer or skip")
    answer = data.answer.strip()
    if row.template_id == "secret_menu":
        if data.dish_id is None or len(answer) > 240:
            raise HTTPException(422, "Choose a dish and a reason up to 240 characters")
        if not any(d["id"] == data.dish_id for d in matching_catalog(db)["dishes"]):
            raise HTTPException(422, "Choose an available dish")
        answer = json.dumps({"dish_id": data.dish_id, "reason": answer}, ensure_ascii=False)
    elif data.dish_id is not None:
        raise HTTPException(422, "This question takes a text answer")
    db.add(ActivityAnswer(activity_id=activity_id, user_id=user.id, answer=answer))
    db.flush()
    count = db.scalar(
        select(func.count())
        .select_from(ActivityAnswer)
        .where(ActivityAnswer.activity_id == activity_id)
    )
    if count == len(row.participants):
        row.status = "revealed"
    db.commit()
    return present_activity(db, row, user.id)


@router.post(
    "/conversations/{identifier}/activities/{activity_id}/cancel", response_model=ActivityResponse
)
def cancel_activity(
    identifier: str, activity_id: str, db=Depends(get_db), user=Depends(current_user)
):
    lock(db)
    require_conversation(db, identifier, user.id)
    row = db.get(Activity, activity_id)
    if row is None or row.conversation_id != identifier:
        raise HTTPException(404, "Activity unavailable")
    if row.status == "active":
        row.status = "cancelled"
    db.commit()
    return present_activity(db, row, user.id)
