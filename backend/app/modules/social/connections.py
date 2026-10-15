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
from app.modules.auth.interface import account_by_id, account_name
from app.modules.notifications.interface import emit, invalidate_connection, invalidate_pair
from app.modules.social.interface import blocked, pair_key
from app.modules.social.models import Block, Follow, FriendCode, Friendship

router = APIRouter(prefix="/social", tags=["connections"],
                   responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 422)})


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
    friend_status: Literal["none", "incoming", "outgoing", "friends"]
    following: bool
    followed_by: bool
    blocked: bool


def person(db, viewer, target):
    friend = db.get(Friendship, pair_key(viewer, target))
    status = "none"
    if friend:
        status = (
            "friends"
            if friend.status == "accepted"
            else ("outgoing" if friend.requester_id == viewer else "incoming")
        )
    return PersonResponse(
        user_id=target,
        display_name=account_name(db, target),
        friend_status=status,
        following=db.get(Follow, (viewer, target)) is not None,
        followed_by=db.get(Follow, (target, viewer)) is not None,
        blocked=db.get(Block, (viewer, target)) is not None,
    )


def target_account(db, viewer, identifier):
    target = account_by_id(db, str(identifier))
    if target is None or blocked(db, viewer, str(identifier)):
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
    if group in ("friends", "incoming", "outgoing"):
        query = select(Friendship).where(
            or_(Friendship.first_id == user.id, Friendship.second_id == user.id)
        )
        query = query.where(Friendship.status == ("accepted" if group == "friends" else "pending"))
        if group != "friends":
            query = query.where(
                (Friendship.requester_id == user.id)
                if group == "outgoing"
                else (Friendship.requester_id != user.id)
            )
        rows = db.scalars(
            query.order_by(Friendship.created_at.desc(), Friendship.pair_key)
            .offset(offset)
            .limit(limit)
        )
        ids = [r.second_id if r.first_id == user.id else r.first_id for r in rows]
    else:
        model = Block if group == "blocked" else Follow
        own, other = (
            (model.target_id, model.owner_id)
            if group == "followers"
            else (model.owner_id, model.target_id)
        )
        ids = list(
            db.scalars(
                select(other).where(own == user.id).order_by(other).offset(offset).limit(limit)
            )
        )
    return [person(db, user.id, identifier) for identifier in ids]


@router.post("/friends", response_model=PersonResponse, status_code=201)
def request_friend(data: CodeInput, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    code = db.scalar(select(FriendCode).where(FriendCode.code == data.code))
    if code is None:
        raise HTTPException(404, "Friend code unavailable")
    target = target_account(db, user.id, code.user_id)
    key = pair_key(user.id, target.id)
    row = db.get(Friendship, key)
    if row is None:
        first, second = sorted((user.id, target.id))
        invalidate_connection(db, user.id, target.id, kind="friend_request")
        emit(db, target.id, user.id, "friend_request", "connection", user.id)
        db.add(
            Friendship(
                pair_key=key,
                first_id=first,
                second_id=second,
                requester_id=user.id,
                status="pending",
                created_at=int(time.time()),
            )
        )
    # A reciprocal request never substitutes for explicit acceptance.
    db.commit()
    return person(db, user.id, target.id)


@router.post("/friends/{identifier}/accept", response_model=PersonResponse)
def accept_friend(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    target_account(db, user.id, identifier)
    row = db.get(Friendship, pair_key(user.id, str(identifier)))
    if row is None:
        raise HTTPException(404, "Request unavailable")
    if row.requester_id == user.id:
        raise HTTPException(403, "Only the recipient can accept")
    if row.status != "accepted":
        invalidate_connection(db, user.id, str(identifier), kind="friend_request")
        emit(db, str(identifier), user.id, "friend_accepted", "connection", user.id)
        row.status = "accepted"
    db.commit()
    return person(db, user.id, str(identifier))


@router.get("/people/{identifier}", response_model=PersonResponse)
def connection_person(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    target = target_account(db, user.id, identifier)
    return person(db, user.id, target.id)


@router.delete("/friends/{identifier}", status_code=204)
def remove_friend(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    row = db.get(Friendship, pair_key(user.id, str(identifier)))
    if row:
        db.delete(row)
        invalidate_pair(db, user.id, str(identifier), albums_only=True)
        invalidate_connection(db, user.id, str(identifier), kind="friend_request")
        invalidate_connection(db, user.id, str(identifier), kind="friend_accepted")
    db.commit()
    return Response(status_code=204)


@router.post("/follows/{identifier}", response_model=PersonResponse)
def follow(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    target_account(db, user.id, identifier)
    key = (user.id, str(identifier))
    if db.get(Follow, key) is None:
        db.add(Follow(owner_id=user.id, target_id=str(identifier)))
        emit(db, str(identifier), user.id, "follow", "connection", user.id)
    db.commit()
    return person(db, user.id, str(identifier))


@router.delete("/follows/{identifier}", status_code=204)
def unfollow(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    invalidate_connection(db, user.id, str(identifier), kind="follow")
    db.execute(
        delete(Follow).where(Follow.owner_id == user.id, Follow.target_id == str(identifier))
    )
    db.commit()
    return Response(status_code=204)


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
    db.execute(delete(Friendship).where(Friendship.pair_key == pair_key(user.id, target)))
    invalidate_pair(db, user.id, target)
    db.execute(
        delete(Follow).where(
            or_(
                and_(Follow.owner_id == user.id, Follow.target_id == target),
                and_(Follow.owner_id == target, Follow.target_id == user.id),
            )
        )
    )
    db.commit()
    return Response(status_code=204)


@router.delete("/blocks/{identifier}", status_code=204)
def unblock(identifier: UUID, db: Session = Depends(get_db), user=Depends(current_user)):
    lock(db)
    db.execute(delete(Block).where(Block.owner_id == user.id, Block.target_id == str(identifier)))
    db.commit()
    return Response(status_code=204)
