import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.media import delete_image, media_path, save_image
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.auth.interface import account_by_email, account_by_id, account_name
from app.modules.social.interface import are_friends, require_friend
from app.modules.together.locations import receipts
from app.modules.together.models import Memory, Streak, StreakEvent, TogetherSession
from app.modules.together.policy import continuity, decide_credit, taiwan_month
from app.modules.together.schemas import (
    ConfirmationInput,
    InvitationInput,
    MemoryInput,
    MemoryResponse,
    SessionResponse,
    StreakResponse,
)

router = APIRouter(prefix="/together", tags=["together"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 413, 422)},
)


def write_lock(db):
    # Auth SELECTs precede this; Python sqlite has not begun a write transaction.
    # Serialize before reading any mutable pair/session state.
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")


def participant(db, identifier, user):
    session = db.get(TogetherSession, identifier)
    if session is None or user.id not in (session.inviter_id, session.invitee_id):
        raise HTTPException(404, "Session unavailable")
    return session


def present(db, session, user):
    event = db.get(StreakEvent, session.id)
    partner = session.invitee_id if user.id == session.inviter_id else session.inviter_id
    return SessionResponse(
        id=session.id, inviter_id=session.inviter_id, invitee_id=session.invitee_id,
        partner_name=account_name(db, partner), status=session.status,
        created_at=session.created_at, completed_at=session.completed_at,
        inviter_confirmed=session.inviter_confirmed, invitee_confirmed=session.invitee_confirmed,
        verification=session.verification, recovery_requested=session.recovery_requested,
        credited=event is not None, recovered=bool(event and event.recovery),
        friendship_active=are_friends(db, user.id, partner),
    )


@router.get("/sessions", response_model=list[SessionResponse])
def sessions(db: Session = Depends(get_db), user=Depends(current_user),
             offset: int = Query(0, ge=0, le=100000), limit: int = Query(20, ge=1, le=50)):
    rows = db.scalars(select(TogetherSession).where(or_(
        TogetherSession.inviter_id == user.id, TogetherSession.invitee_id == user.id,
    )).order_by(TogetherSession.created_at.desc(), TogetherSession.id).offset(offset).limit(limit))
    return [present(db, row, user) for row in rows]


@router.post("/sessions", response_model=SessionResponse, status_code=201)
def invite(data: InvitationInput, db: Session = Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    partner = (account_by_id(db, str(data.friend_id)) if data.friend_id else
               account_by_email(db, data.email))
    if partner is None:
        raise HTTPException(404, "Invitation unavailable. Ask your partner to create an account")
    if partner.id == user.id:
        raise HTTPException(422, "Choose another person")
    require_friend(db, user.id, partner.id)
    pair = ":".join(sorted((user.id, partner.id)))
    pending = db.scalar(select(TogetherSession).where(
        TogetherSession.pair_key == pair, TogetherSession.status.in_(["invited", "accepted"]),
    ))
    if pending:
        raise HTTPException(409, "There is already an active invitation for this pair")
    session = TogetherSession(id=str(uuid.uuid4()), inviter_id=user.id, invitee_id=partner.id,
                              pair_key=pair, status="invited", created_at=int(time.time()))
    db.add(session)
    db.commit()
    return present(db, session, user)


@router.post("/sessions/{identifier}/accept", response_model=SessionResponse)
def accept(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    session = participant(db, identifier, user)
    if user.id != session.invitee_id:
        raise HTTPException(403, "Only the invited person can accept")
    require_friend(db, session.inviter_id, session.invitee_id)
    if session.status == "invited":
        session.status = "accepted"
    elif session.status != "accepted":
        raise HTTPException(409, "This invitation is closed")
    db.commit()
    return present(db, session, user)


@router.post("/sessions/{identifier}/cancel", response_model=SessionResponse)
def cancel(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    session = participant(db, identifier, user)
    if session.status == "completed":
        raise HTTPException(409, "Completed sessions cannot be cancelled")
    session.status = "cancelled"
    db.commit()
    receipts.clear(session)
    return present(db, session, user)


@router.post("/sessions/{identifier}/confirm", response_model=SessionResponse)
def confirm(identifier: str, data: ConfirmationInput, db: Session = Depends(get_db),
            user=Depends(current_user)):
    write_lock(db)
    session = participant(db, identifier, user)
    require_friend(db, session.inviter_id, session.invitee_id)
    if session.status == "completed":
        db.commit()
        return present(db, session, user)
    if session.status != "accepted":
        raise HTTPException(409, "Accept the invitation before confirming")
    now = int(time.time())
    receipts.put(session.id, user.id, data.location, now)
    role = "inviter" if user.id == session.inviter_id else "invitee"
    setattr(session, role + "_confirmed", True)
    setattr(session, role + "_method", data.method)
    session.recovery_requested = session.recovery_requested or data.recover
    if session.inviter_confirmed and session.invitee_confirmed:
        method = "manual"
        if session.inviter_method == session.invitee_method == "gps":
            receipts.verify(session, now)
            method = "gps"
        session.status, session.completed_at, session.verification = "completed", now, method
        streak = db.get(Streak, session.pair_key)
        if streak is None:
            streak = Streak(pair_key=session.pair_key, count=0)
            db.add(streak)
        events = list(db.scalars(select(StreakEvent).where(
            StreakEvent.pair_key == session.pair_key,
        )))
        decision = decide_credit(streak.count, streak.last_credit_at, events, now,
                                 session.recovery_requested)
        if decision.credited:
            streak.count, streak.last_credit_at = decision.count, now
            db.add(StreakEvent(session_id=session.id, pair_key=session.pair_key,
                               credited_at=now, recovery=decision.recovered))
    db.commit()
    if session.status == "completed":
        receipts.clear(session)
    return present(db, session, user)


@router.get("/streaks", response_model=list[StreakResponse])
def streaks(db: Session = Depends(get_db), user=Depends(current_user)):
    now = int(time.time())
    result = []
    for row in db.scalars(select(Streak).order_by(Streak.pair_key)):
        people = row.pair_key.split(":")
        if user.id not in people:
            continue
        events = list(db.scalars(select(StreakEvent).where(StreakEvent.pair_key == row.pair_key)))
        used = sum(e.recovery and taiwan_month(e.credited_at) == taiwan_month(now) for e in events)
        state = continuity(row.last_credit_at, now)
        result.append(StreakResponse(
            partner_id=next(p for p in people if p != user.id),
            partner_name=account_name(db, next(p for p in people if p != user.id)),
            count=row.count if state == "active" else 0, last_credit_at=row.last_credit_at,
            state=state, recovery_uses_remaining=max(0, 2 - used),
        ))
    return result


def present_memory(db, memory):
    return MemoryResponse(id=memory.id, session_id=memory.session_id,
                          contributor_name=account_name(db, memory.owner_id),
                          caption=memory.caption, created_at=memory.created_at,
                          image_path=f"/together/memories/{memory.id}/image")


@router.get("/sessions/{identifier}/memories", response_model=list[MemoryResponse])
def memories(identifier: str, db: Session = Depends(get_db), user=Depends(current_user),
             offset: int = Query(0, ge=0, le=100000), limit: int = Query(20, ge=1, le=50)):
    session = participant(db, identifier, user)
    require_friend(db, session.inviter_id, session.invitee_id)
    rows = db.scalars(select(Memory).where(Memory.session_id == identifier)
                      .order_by(Memory.created_at.desc(), Memory.id).offset(offset).limit(limit))
    return [present_memory(db, memory) for memory in rows]


@router.post("/sessions/{identifier}/memories", response_model=MemoryResponse, status_code=201)
def add_memory(identifier: str, data: MemoryInput, db: Session = Depends(get_db),
               user=Depends(current_user)):
    write_lock(db)
    session = participant(db, identifier, user)
    require_friend(db, session.inviter_id, session.invitee_id)
    if session.status != "completed":
        raise HTTPException(409, "Complete the session before adding a memory")
    key = save_image(data.image_base64)
    memory = Memory(id=str(uuid.uuid4()), session_id=session.id, owner_id=user.id,
                    caption=data.caption.strip(), media_key=key, created_at=int(time.time()))
    db.add(memory)
    try:
        db.commit()
    except Exception:
        db.rollback()
        delete_image(key)
        raise
    return present_memory(db, memory)


@router.get("/memories/{identifier}/image")
def memory_image(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    memory = db.get(Memory, identifier)
    if memory is None:
        raise HTTPException(404, "Memory unavailable")
    session = participant(db, memory.session_id, user)
    require_friend(db, session.inviter_id, session.invitee_id)
    path = media_path(memory.media_key)
    if not path.is_file():
        raise HTTPException(404, "Photo unavailable")
    return FileResponse(path, media_type="image/jpeg")
