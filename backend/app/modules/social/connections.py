"""Social-owned relationship policy exposed to Together through interface.py."""

import secrets
import time
from typing import Literal
from uuid import UUID

import qrcode
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import and_, delete, or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.auth.interface import account_by_id, account_name, visible_avatar_path
from app.modules.auth.models import User
from app.modules.notifications.interface import (
    emit,
    invalidate_connection,
    invalidate_pair,
    invalidate_reconnection,
)
from app.modules.social.interface import (
    active_follow,
    are_friends,
    blocked,
    can_discover,
    can_request_reconnection,
    can_view_profile,
    discoverable_expression,
    pair_key,
)
from app.modules.social.models import (
    Block,
    Follow,
    FriendCode,
    Friendship,
    Reconnection,
    Restriction,
)

router = APIRouter(
    prefix="/social",
    tags=["connections"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 422)},
)


def lock(db):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")


class CodeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(min_length=20, max_length=24)

    @field_validator("code")
    @classmethod
    def normalize(cls, value):
        normalized = value.replace("-", "").strip().upper()
        if len(normalized) != 20 or any(c not in "0123456789ABCDEF" for c in normalized):
            raise ValueError("Enter the 20-character friend code")
        return normalized


class CodeResponse(BaseModel):
    code: str
    qr_path: str = "/social/friend-code/image"


class PersonResponse(BaseModel):
    user_id: str
    display_name: str
    avatar_path: str | None = None
    friend_status: Literal["none", "incoming", "outgoing", "friends"]
    following: bool
    followed_by: bool
    blocked: bool
    username: str | None = None
    is_private: bool = False
    requested: bool = False
    follow_state: str = "Follow"
    can_view_content: bool = False
    can_reconnect: bool = False
    reconnect_pending: bool = False
    bio: str | None = None


def person(db, viewer, target):
    account = account_by_id(db, target)
    outgoing = db.get(Follow, (viewer, target))
    incoming = db.get(Follow, (target, viewer))
    following = active_follow(db, viewer, target)
    followed_by = active_follow(db, target, viewer)
    status = "none"
    invite = pending_invite(db, viewer, target)
    if are_friends(db, viewer, target):
        status = "friends"
    elif invite is not None:
        status = "outgoing" if invite.requester_id == viewer else "incoming"
    elif incoming and incoming.status == "pending":
        status = "incoming"
    elif outgoing and outgoing.status == "pending":
        status = "outgoing"
    reconnect = db.get(Reconnection, (viewer, target))
    return PersonResponse(
        user_id=target,
        display_name=account_name(db, target),
        avatar_path=visible_avatar_path(db, viewer, target),
        friend_status=status,
        following=following,
        followed_by=followed_by,
        blocked=db.get(Block, (viewer, target)) is not None,
        username=account.username if "@" not in account.username else None,
        is_private=account.is_private,
        requested=bool(outgoing and outgoing.status == "pending"),
        follow_state=(
            "Friends"
            if status == "friends"
            else "Following"
            if following
            else "Requested"
            if outgoing
            else "Follow back"
            if followed_by
            else "Follow"
        ),
        can_view_content=can_view_profile(db, viewer, target),
        can_reconnect=can_request_reconnection(db, viewer, target),
        reconnect_pending=bool(reconnect and reconnect.status == "pending"),
        bio=account.bio if can_view_profile(db, viewer, target) else None,
    )


def pending_invite(db, first, second):
    """A friend request: friendship means mutual follows, so this only records the intent."""
    row = db.get(Friendship, pair_key(first, second))
    return row if row is not None and row.status == "pending" else None


def clear_invite(db, first, second):
    db.execute(delete(Friendship).where(Friendship.pair_key == pair_key(first, second)))


def target_account(db, viewer, identifier, *, discovery=False):
    target = account_by_id(db, str(identifier))
    if target is None or not (
        can_discover(db, viewer, str(identifier))
        if discovery
        else not blocked(db, viewer, str(identifier))
    ):
        raise HTTPException(404, "Person unavailable")
    if viewer == target.id:
        raise HTTPException(422, "Choose another person")
    return target


def code_for(db, user_id):
    row = db.get(FriendCode, user_id)
    if row is None:
        row = FriendCode(user_id=user_id, code=secrets.token_hex(10).upper())
        db.add(row)
        db.flush()
    return row.code


@router.get("/friend-code", response_model=CodeResponse)
def own_code(db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    value = code_for(db, user.id)
    db.commit()
    return CodeResponse(code=value)


@router.post("/friend-code/rotate", response_model=CodeResponse)
def rotate_code(db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    code_for(db, user.id)
    row = db.get(FriendCode, user.id)
    row.code = secrets.token_hex(10).upper()
    db.commit()
    return CodeResponse(code=row.code)


@router.get("/friend-code/image")
def code_image(db: Session = Depends(get_db), user=Depends(current_user)):
    import io

    lock(db)
    value = code_for(db, user.id)
    db.commit()
    stream = io.BytesIO()
    # Plain code: no token/email, remote QR service, or invented deployment URL.
    qrcode.make(value).save(stream, format="PNG")
    return Response(stream.getvalue(), media_type="image/png")


@router.get("/connections", response_model=list[PersonResponse])
def connections(
    group: Literal["friends", "incoming", "outgoing", "following", "followers", "blocked"],
    offset: int = Query(0, ge=0, le=100000),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    from app.modules.social.interface import friends_expression, unblocked_expression

    if group == "blocked":
        ids = list(
            db.scalars(
                select(Block.target_id)
                .where(Block.owner_id == user.id)
                .order_by(Block.target_id)
                .offset(offset)
                .limit(limit)
            )
        )
    else:
        incoming = group in ("incoming", "followers")
        own, other = (
            (Follow.target_id, Follow.owner_id) if incoming else (Follow.owner_id, Follow.target_id)
        )
        query = select(other).where(
            own == user.id,
            Follow.status == ("pending" if group in ("incoming", "outgoing") else "active"),
            unblocked_expression(user.id, other),
        )
        if group == "friends":
            query = query.where(friends_expression(user.id, other))
        ids = list(db.scalars(query.order_by(other).offset(offset).limit(limit)))
    return [person(db, user.id, identifier) for identifier in ids]


def add_follow(db, owner, target):
    account = target_account(db, owner, target)
    row = db.get(Follow, (owner, target))
    if row is None:
        row = Follow(
            owner_id=owner,
            target_id=target,
            status="pending" if account.is_private else "active",
            created_at=int(time.time()),
        )
        db.add(row)
        emit(
            db,
            target,
            owner,
            "friend_request" if account.is_private else "follow",
            "connection",
            owner,
        )
        db.flush()
    promote(db, owner, target)


def promote(db, first, second):
    if are_friends(db, first, second):
        clear_invite(db, first, second)
        from app.modules.together.interface import promote_friend_connection

        promote_friend_connection(db, first, second)


@router.get("/search", response_model=list[PersonResponse])
def search(
    q: str = Query(min_length=1, max_length=254),
    offset: int = Query(0, ge=0, le=100000),
    db=Depends(get_db),
    user=Depends(current_user),
):
    # Escape LIKE wildcards: literal usernames, never a public directory dump.
    escaped = q.strip().lower().replace("!", "!!").replace("%", "!%").replace("_", "!_")
    rows = db.scalars(
        select(User)
        .where(
            User.id != user.id,
            ~User.username.contains("@"),
            User.username.startswith(escaped, escape="!"),
            discoverable_expression(user.id, User.id),
        )
        .order_by(User.username)
        .offset(offset)
        .limit(20)
    )
    return [person(db, user.id, row.id) for row in rows]


@router.post("/friends", response_model=PersonResponse, status_code=201)
def request_friend(data: CodeInput, db: Session = Depends(get_db), user=Depends(current_user)):
    """Compatibility entry: a friend code creates only the caller's directed follow."""
    lock(db)
    code = db.scalar(select(FriendCode).where(FriendCode.code == data.code))
    if code is None:
        raise HTTPException(404, "Friend code unavailable")
    target_account(db, user.id, code.user_id, discovery=True)
    if not can_request_reconnection(db, user.id, code.user_id):
        add_follow(db, user.id, code.user_id)
    db.commit()
    return person(db, user.id, code.user_id)


@router.post("/friends/{identifier}/request", response_model=PersonResponse)
def invite_friend(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    """Add friend: follow them and ask them to follow back. Their acceptance makes both follow."""
    lock(db)
    target = str(identifier)
    if target == user.id:
        raise HTTPException(422, "Choose another person")
    target_account(db, user.id, target, discovery=True)
    add_follow(db, user.id, target)
    if not are_friends(db, user.id, target) and pending_invite(db, user.id, target) is None:
        first, second = sorted((user.id, target))
        db.add(
            Friendship(
                pair_key=pair_key(first, second),
                first_id=first,
                second_id=second,
                requester_id=user.id,
                status="pending",
                created_at=int(time.time()),
            )
        )
        emit(db, target, user.id, "friend_request", "connection", user.id)
    db.commit()
    return person(db, user.id, target)


@router.post("/friends/{identifier}/accept", response_model=PersonResponse)
@router.post("/follow-requests/{identifier}/accept", response_model=PersonResponse)
def accept_friend(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    target = str(identifier)
    target_account(db, user.id, target)
    row = db.get(Follow, (target, user.id))
    invite = pending_invite(db, user.id, target)
    if invite is not None and invite.requester_id == user.id:
        invite = None
    if row is None and invite is None:
        raise HTTPException(404, "Request unavailable")
    if row is not None and row.status == "pending":
        row.status = "active"
        invalidate_connection(db, user.id, target, kind="friend_request")
        emit(db, target, user.id, "follow_approved", "connection", user.id)
        db.flush()
    if invite is not None:
        # Accepting a friend request makes both people follow each other.
        if row is None:
            db.add(
                Follow(
                    owner_id=target, target_id=user.id, status="active", created_at=int(time.time())
                )
            )
        mine = db.get(Follow, (user.id, target))
        if mine is None:
            db.add(
                Follow(
                    owner_id=user.id, target_id=target, status="active", created_at=int(time.time())
                )
            )
        else:
            mine.status = "active"
        invalidate_connection(db, user.id, target, kind="friend_request")
        emit(db, target, user.id, "friend_accepted", "connection", user.id)
        db.flush()
    promote(db, user.id, target)
    db.commit()
    return person(db, user.id, target)


@router.get("/people/{identifier}", response_model=PersonResponse)
def connection_person(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    target = target_account(db, user.id, identifier, discovery=True)
    return person(db, user.id, target.id)


@router.delete("/follow-requests/{identifier}", status_code=204)
@router.delete("/followers/{identifier}", status_code=204)
def remove_follower(identifier: UUID, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    db.execute(
        delete(Follow).where(Follow.owner_id == str(identifier), Follow.target_id == user.id)
    )
    clear_invite(db, user.id, str(identifier))
    invalidate_pair(db, user.id, str(identifier), albums_only=True)
    invalidate_connection(db, user.id, str(identifier))
    db.commit()
    return Response(status_code=204)


@router.delete("/friends/{identifier}", status_code=204)
def unfriend(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    """Unfriend removes both follows and any pending friend request."""
    lock(db)
    target = str(identifier)
    db.execute(
        delete(Follow).where(
            or_(
                and_(Follow.owner_id == user.id, Follow.target_id == target),
                and_(Follow.owner_id == target, Follow.target_id == user.id),
            )
        )
    )
    clear_invite(db, user.id, target)
    invalidate_pair(db, user.id, target, albums_only=True)
    invalidate_connection(db, user.id, target)
    db.commit()
    return Response(status_code=204)


@router.delete("/follows/{identifier}", status_code=204)
def unfollow(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    db.execute(
        delete(Follow).where(Follow.owner_id == user.id, Follow.target_id == str(identifier))
    )
    invalidate_pair(db, user.id, str(identifier), albums_only=True)
    invalidate_connection(db, user.id, str(identifier))
    db.commit()
    return Response(status_code=204)


@router.post("/follows/{identifier}", response_model=PersonResponse)
def follow(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    add_follow(db, user.id, str(identifier))
    db.commit()
    return person(db, user.id, str(identifier))


class PrivacyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    is_private: bool
    approve_pending: bool = False


@router.put("/privacy")
def privacy(data: PrivacyInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    db.refresh(user)
    if user.is_private and not data.is_private and not data.approve_pending:
        raise HTTPException(422, "Confirm that valid pending requests will become approved follows")
    user.is_private = data.is_private
    if not data.is_private:
        for row in db.scalars(
            select(Follow).where(Follow.target_id == user.id, Follow.status == "pending")
        ):
            if not blocked(db, row.owner_id, user.id):
                row.status = "active"
                db.flush()
                promote(db, row.owner_id, user.id)
            else:
                db.delete(row)
    db.commit()
    return {"is_private": user.is_private}


@router.get("/counts")
def counts(db=Depends(get_db), user=Depends(current_user)):
    from sqlalchemy import func

    from app.modules.social.interface import friends_expression, unblocked_expression

    following = db.scalar(
        select(func.count())
        .select_from(Follow)
        .where(
            Follow.owner_id == user.id,
            Follow.status == "active",
            unblocked_expression(user.id, Follow.target_id),
        )
    )
    followers = db.scalar(
        select(func.count())
        .select_from(Follow)
        .where(
            Follow.target_id == user.id,
            Follow.status == "active",
            unblocked_expression(user.id, Follow.owner_id),
        )
    )
    friends = db.scalar(
        select(func.count())
        .select_from(User)
        .where(
            User.id != user.id,
            friends_expression(user.id, User.id),
            unblocked_expression(user.id, User.id),
        )
    )
    return {"following": following, "followers": followers, "friends": friends}


@router.post("/restrictions/{identifier}", status_code=204)
def end_connection(identifier: UUID, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    target = str(identifier)
    if target == user.id or account_by_id(db, target) is None:
        raise HTTPException(404, "Person unavailable")
    if db.get(Restriction, (user.id, target)) is None:
        db.add(Restriction(owner_id=user.id, target_id=target, created_at=int(time.time())))
    sever(db, user.id, target)
    db.commit()
    return Response(status_code=204)


def sever(db, first, second):
    from app.modules.together.interface import end_pair

    clear_invite(db, first, second)
    db.execute(
        delete(Follow).where(
            or_(
                and_(Follow.owner_id == first, Follow.target_id == second),
                and_(Follow.owner_id == second, Follow.target_id == first),
            )
        )
    )
    for row in db.scalars(
        select(Reconnection).where(
            or_(
                and_(Reconnection.owner_id == first, Reconnection.target_id == second),
                and_(Reconnection.owner_id == second, Reconnection.target_id == first),
            ),
            Reconnection.status == "pending",
        )
    ):
        row.status, row.updated_at = "cancelled", int(time.time())
    invalidate_pair(db, first, second)
    end_pair(db, first, second)


@router.get("/reconnections")
def reconnections(db=Depends(get_db), user=Depends(current_user)):
    rows = db.scalars(
        select(Reconnection).where(
            Reconnection.target_id == user.id, Reconnection.status == "pending"
        )
    )
    return [
        {
            "user_id": r.owner_id,
            "display_name": account_name(db, r.owner_id),
            "consent": (
                "Accepting reconnects you and approves both follows, including private accounts."
            ),
        }
        for r in rows
        if can_request_reconnection(db, r.owner_id, user.id)
    ]


@router.post("/reconnections/{identifier}")
def request_reconnection(identifier: UUID, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    target, now = str(identifier), int(time.time())
    if not can_request_reconnection(db, user.id, target):
        raise HTTPException(404, "Connection unavailable")
    row = db.get(Reconnection, (user.id, target))
    if row is None:
        row = Reconnection(
            owner_id=user.id, target_id=target, status="pending", created_at=now, updated_at=now
        )
        db.add(row)
        emit(db, target, user.id, "reconnection", "reconnection", user.id)
    elif row.status != "pending":
        if now - row.updated_at < 86400:
            raise HTTPException(429, "Wait before requesting reconnection again")
        row.status, row.created_at, row.updated_at = "pending", now, now
        invalidate_reconnection(db, user.id, target)
        emit(db, target, user.id, "reconnection", "reconnection", user.id)
    db.commit()
    return {"status": "pending"}


@router.post("/reconnections/{identifier}/{action}")
def resolve_reconnection(
    identifier: UUID,
    action: Literal["accept", "decline", "cancel"],
    db=Depends(get_db),
    user=Depends(current_user),
):
    from app.modules.social.interface import accept_mutual_follows

    lock(db)
    first, second = (user.id, str(identifier)) if action == "cancel" else (str(identifier), user.id)
    row = db.get(Reconnection, (first, second))
    if row and row.status == "accepted" and action == "accept" and are_friends(db, first, second):
        return {"status": "accepted"}
    if row is None or not can_request_reconnection(db, first, second):
        raise HTTPException(404, "Connection unavailable")
    result = {"accept": "accepted", "decline": "declined", "cancel": "cancelled"}[action]
    if row.status == "pending":
        row.status, row.updated_at = result, int(time.time())
        invalidate_reconnection(db, first, second)
        if action == "accept":
            db.delete(db.get(Restriction, (first, second)))
            db.flush()
            accept_mutual_follows(db, first, second)
    elif row.status != result:
        raise HTTPException(409, "Request is no longer pending")
    db.commit()
    return {"status": row.status}


@router.post("/blocks/{identifier}", status_code=204)
def block(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    target = str(identifier)
    if target == user.id:
        raise HTTPException(422, "Choose another person")
    if account_by_id(db, target) is None:
        raise HTTPException(404, "Person unavailable")
    if db.get(Block, (user.id, target)) is None:
        db.add(Block(owner_id=user.id, target_id=target))
    sever(db, user.id, target)
    db.commit()
    return Response(status_code=204)


@router.delete("/blocks/{identifier}", status_code=204)
def unblock(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    db.execute(delete(Block).where(Block.owner_id == user.id, Block.target_id == str(identifier)))
    db.commit()
    return Response(status_code=204)
