import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.media import delete_image, media_path, save_image
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.auth.interface import account_by_email, account_by_id, account_name
from app.modules.capture.interface import ticket_for
from app.modules.food.interface import shop_reference, venue
from app.modules.notifications.interface import emit, invalidate_target
from app.modules.social.interface import are_friends, blocked, require_friend, unblocked_expression
from app.modules.together.interface import camera_session, streak_history
from app.modules.together.locations import receipts, verify_venue
from app.modules.together.models import (
    MealPhoto,
    MealShop,
    Memory,
    Streak,
    StreakEvent,
    TogetherSession,
    VenueChange,
)
from app.modules.together.policy import continuity, decide_credit, taiwan_month
from app.modules.together.schemas import (
    ConfirmationInput,
    InvitationInput,
    MealPhotoInput,
    MealPhotoResponse,
    MealShopResponse,
    MemoryInput,
    MemoryResponse,
    SessionResponse,
    ShopChoice,
    StreakResponse,
    VenueChangeInput,
    VenueChangeResponse,
)

router = APIRouter(
    prefix="/together",
    tags=["together"],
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
    if blocked(db, session.inviter_id, session.invitee_id):
        raise HTTPException(404, "Session unavailable")
    return session


def present(db, session, user):
    event = db.get(StreakEvent, session.id)
    partner = session.invitee_id if user.id == session.inviter_id else session.inviter_id
    active = are_friends(db, user.id, partner)
    canteen = venue(db, session.canteen_id) if session.canteen_id else None
    change = db.scalar(select(VenueChange).where(
        VenueChange.session_id == session.id, VenueChange.status == "pending"))
    photos = list(db.scalars(select(MealPhoto).where(MealPhoto.session_id == session.id)))
    shops = list(db.scalars(select(MealShop).where(MealShop.session_id == session.id)))
    expires = session.gps_verified_at + 600 if session.gps_verified_at else None
    return SessionResponse(
        id=session.id, inviter_id=session.inviter_id, invitee_id=session.invitee_id,
        partner_name=account_name(db, partner), status=session.status,
        created_at=session.created_at, completed_at=session.completed_at,
        inviter_confirmed=session.inviter_confirmed, invitee_confirmed=session.invitee_confirmed,
        verification=("test" if session.confirmation_mode == "test"
                      and session.status == "completed" else session.verification),
        recovery_requested=session.recovery_requested,
        credited=event is not None, recovered=bool(event and event.recovery),
        friendship_active=active, policy_version=session.policy_version,
        confirmation_mode=session.confirmation_mode,
        canteen_id=session.canteen_id, canteen_name=canteen.name if canteen else None,
        venue_version=session.venue_version, venue_locked=session.venue_locked,
        gps_ready=bool(expires and int(time.time()) <= expires), gps_expires_at=expires,
        photos=[MealPhotoResponse(id=p.id, owner_id=p.owner_id,
            author_name=account_name(db, p.owner_id),
            created_at=p.created_at,
            image_path=f"/together/photos/{p.id}/image") for p in sorted(photos,
                key=lambda p: p.owner_id != session.inviter_id)] if active else [],
        shops=[MealShopResponse(user_id=s.user_id, shop_id=s.shop_id,
            shop_name=shop_reference(db, s.shop_id, session.canteen_id).name) for s in shops]
            if active else [],
        venue_change=VenueChangeResponse(id=change.id, requester_id=change.requester_id,
            canteen_id=change.canteen_id, canteen_name=venue(db, change.canteen_id).name,
            venue_version=change.venue_version) if change and active else None,
    )


@router.get("/sessions", response_model=list[SessionResponse])
def sessions(
    db: Session = Depends(get_db),
    user=Depends(current_user),
    offset: int = Query(0, ge=0, le=100000),
    limit: int = Query(20, ge=1, le=50),
):
    rows = db.scalars(
        select(TogetherSession)
        .where(
            or_(
                TogetherSession.inviter_id == user.id,
                TogetherSession.invitee_id == user.id,
            ),
            unblocked_expression(TogetherSession.inviter_id, TogetherSession.invitee_id),
        )
        .order_by(TogetherSession.created_at.desc(), TogetherSession.id)
        .offset(offset)
        .limit(limit)
    )
    return [present(db, row, user) for row in rows]


@router.post("/sessions", response_model=SessionResponse, status_code=201)
def invite(data: InvitationInput, db: Session = Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    partner = (account_by_id(db, str(data.friend_id)) if data.friend_id else
               account_by_email(db, data.email))
    if partner is None or blocked(db, user.id, partner.id):
        raise HTTPException(404, "Invitation unavailable")
    if partner.id == user.id:
        raise HTTPException(422, "Choose another person")
    require_friend(db, user.id, partner.id)
    canteen = venue(db, data.canteen_id, gps=True)
    pair = ":".join(sorted((user.id, partner.id)))
    pending = db.scalar(select(TogetherSession).where(
        TogetherSession.pair_key == pair, TogetherSession.status.in_(["invited", "accepted"]),
    ))
    if pending:
        raise HTTPException(409, "There is already an active invitation for this pair")
    session = TogetherSession(id=str(uuid.uuid4()), inviter_id=user.id, invitee_id=partner.id,
                              pair_key=pair, status="invited", created_at=int(time.time()),
                              policy_version=2, canteen_id=canteen.id,
                              confirmation_mode="gps" if settings.together_gps_enabled else "test",
                              venue_latitude=canteen.location.latitude,
                              venue_longitude=canteen.location.longitude,
                              venue_radius_m=canteen.location.radius_m)
    db.add(session)
    emit(db, partner.id, user.id, "meal_invite", "session", session.id)
    db.commit()
    return present(db, session, user)


@router.post("/sessions/{identifier}/accept", response_model=SessionResponse)
def accept(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    session = participant(db, identifier, user)
    if user.id != session.invitee_id:
        raise HTTPException(403, "Only the invited person can accept")
    require_friend(db, session.inviter_id, session.invitee_id)
    if session.policy_version != 2:
        raise HTTPException(409, "Cancel this legacy invitation and create a venue-based meal")
    if session.status == "invited":
        session.status = "accepted"
        emit(db, session.inviter_id, user.id, "meal_accepted", "session", session.id)
        invalidate_target(db, "session", session.id, kind="meal_invite")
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
    if session.status != "cancelled":
        other = session.invitee_id if user.id == session.inviter_id else session.inviter_id
        invalidate_target(db, "session", session.id)
        emit(db, other, user.id, "meal_cancelled", "session", session.id)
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
    if session.policy_version != 2:
        raise HTTPException(409, "Cancel this legacy invitation and create a venue-based meal")
    now = int(time.time())
    if session.confirmation_mode == "test" and settings.together_gps_enabled:
        raise HTTPException(409, "Dorm testing is disabled. Cancel and create a GPS meal")
    if data.method != session.confirmation_mode:
        raise HTTPException(422, "Use the meal's confirmation mode; manual fallback is disabled")
    if session.confirmation_mode == "gps":
        verify_venue(session, data.location)
    # This lock is permanent after the first valid GPS, even if receipts expire.
    session.venue_locked = True
    session.recovery_requested = session.recovery_requested or data.recover
    role = "inviter" if user.id == session.inviter_id else "invitee"
    first = not getattr(session, role + "_confirmed")
    setattr(session, role + "_confirmed", True)
    setattr(session, role + "_method", session.confirmation_mode)
    receipts.put(session.id, user.id, data.location, now, test=data.method == "test")
    # A pre-GPS change proposal cannot survive the first successful GPS check.
    for change in db.scalars(select(VenueChange).where(
            VenueChange.session_id == session.id, VenueChange.status == "pending")):
        change.status = "expired"
        invalidate_target(db, "session", session.id, kind="venue_request")
    if session.inviter_confirmed and session.invitee_confirmed:
        try:
            receipts.verify(session, now)
        except HTTPException:
            # Keep this individually valid GPS and venue lock; the other person retries.
            session.gps_verified_at = None
        else:
            session.gps_verified_at = now
    if first:
        other = session.invitee_id if user.id == session.inviter_id else session.inviter_id
        emit(db, other, user.id, "meal_gps", "session", session.id)
    db.commit()
    return present(db, session, user)


@router.get("/streaks", response_model=list[StreakResponse])
def streaks(db: Session = Depends(get_db), user=Depends(current_user)):
    now = int(time.time())
    result = []
    for row in db.scalars(select(Streak).order_by(Streak.pair_key)):
        people = row.pair_key.split(":")
        if user.id not in people or blocked(db, *people):
            continue
        events = streak_history(db, row.pair_key)
        used = sum(e.recovery and taiwan_month(e.credited_at) == taiwan_month(now) for e in events)
        state = continuity(row.last_credit_at, now)
        result.append(
            StreakResponse(
                partner_id=next(p for p in people if p != user.id),
                partner_name=account_name(db, next(p for p in people if p != user.id)),
                count=row.count if state == "active" else 0,
                last_credit_at=row.last_credit_at,
                state=state,
                recovery_uses_remaining=max(0, 2 - used),
            )
        )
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
    raise HTTPException(409, "Historical albums are read-only. Create a new camera meal")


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


@router.get("/sessions/{identifier}", response_model=SessionResponse)
def session_detail(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    return present(db, participant(db, identifier, user), user)


def changeable(session):
    if (session.policy_version != 2 or session.venue_locked
            or session.status not in ("invited", "accepted")):
        raise HTTPException(409, "The canteen is locked after the first GPS confirmation")


@router.post("/sessions/{identifier}/venue-change", response_model=SessionResponse)
def propose_venue(identifier: str, data: VenueChangeInput,
                  db=Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    row = participant(db, identifier, user)
    require_friend(db, row.inviter_id, row.invitee_id)
    changeable(row)
    if data.venue_version != row.venue_version or data.canteen_id == row.canteen_id:
        raise HTTPException(409, "Refresh this meal and choose a different canteen")
    venue(db, data.canteen_id, gps=True)
    pending = db.scalar(select(VenueChange).where(VenueChange.session_id == identifier,
                                                VenueChange.status == "pending"))
    if pending:
        if pending.requester_id == user.id and pending.canteen_id == data.canteen_id:
            return present(db, row, user)
        raise HTTPException(409, "Respond to the current canteen proposal first")
    change = VenueChange(id=str(uuid.uuid4()), session_id=row.id, requester_id=user.id,
        canteen_id=data.canteen_id, venue_version=row.venue_version, status="pending",
        created_at=int(time.time()))
    db.add(change)
    other = row.invitee_id if user.id == row.inviter_id else row.inviter_id
    emit(db, other, user.id, "venue_request", "session", row.id, detail_id=change.id)
    db.commit()
    return present(db, row, user)


@router.post("/sessions/{identifier}/venue-change/{change_id}/accept",
             response_model=SessionResponse)
def accept_venue(identifier: str, change_id: str,
                 db=Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    row = participant(db, identifier, user)
    require_friend(db, row.inviter_id, row.invitee_id)
    changeable(row)
    change = db.get(VenueChange, change_id)
    if change is None or change.session_id != row.id:
        raise HTTPException(404, "Canteen proposal unavailable")
    if change.requester_id == user.id:
        raise HTTPException(403, "Only your partner can accept your proposal")
    if change.status == "accepted" and change.venue_version + 1 == row.venue_version:
        return present(db, row, user)
    if change.status != "pending" or change.venue_version != row.venue_version:
        raise HTTPException(409, "This canteen proposal is no longer current")
    canteen = venue(db, change.canteen_id, gps=True)
    row.canteen_id = canteen.id
    row.venue_latitude, row.venue_longitude = canteen.location.latitude, canteen.location.longitude
    row.venue_radius_m = canteen.location.radius_m
    row.venue_version += 1
    change.status = "accepted"
    invalidate_target(db, "session", row.id, kind="venue_request")
    emit(db, change.requester_id, user.id, "venue_accepted", "session", row.id)
    db.commit()
    return present(db, row, user)


@router.delete("/sessions/{identifier}/venue-change/{change_id}", response_model=SessionResponse)
def reject_venue(identifier: str, change_id: str,
                 db=Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    row = participant(db, identifier, user)
    require_friend(db, row.inviter_id, row.invitee_id)
    change = db.get(VenueChange, change_id)
    if change is None or change.session_id != row.id:
        raise HTTPException(404, "Canteen proposal unavailable")
    if change.status == "pending":
        change.status = "withdrawn" if change.requester_id == user.id else "declined"
        invalidate_target(db, "session", row.id, kind="venue_request")
        if change.requester_id != user.id:
            emit(db, change.requester_id, user.id, "venue_declined", "session", row.id)
    db.commit()
    return present(db, row, user)


@router.post("/sessions/{identifier}/shop", response_model=SessionResponse)
def choose_shop(identifier: str, data: ShopChoice,
                db=Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    row = participant(db, identifier, user)
    require_friend(db, row.inviter_id, row.invitee_id)
    if not row.venue_locked or row.status not in ("accepted", "completed"):
        raise HTTPException(409, "Confirm venue GPS before choosing your optional shop")
    shop_reference(db, data.shop_id, row.canteen_id)
    old = db.get(MealShop, (row.id, user.id))
    if old and old.shop_id != data.shop_id:
        raise HTTPException(409, "You have already chosen your shop for this meal")
    if old is None:
        db.add(MealShop(session_id=row.id, user_id=user.id, shop_id=data.shop_id))
    db.commit()
    return present(db, row, user)


def credit_completed(db, row, now):
    streak = db.get(Streak, row.pair_key)
    if streak is None:
        streak = Streak(pair_key=row.pair_key, count=0)
        db.add(streak)
    events = streak_history(db, row.pair_key)
    decision = decide_credit(
        streak.count, streak.last_credit_at, events, now, row.recovery_requested
    )
    if decision.credited:
        streak.count, streak.last_credit_at = decision.count, now
        db.add(
            StreakEvent(
                session_id=row.id,
                pair_key=row.pair_key,
                credited_at=now,
                recovery=decision.recovered,
            )
        )


@router.post("/sessions/{identifier}/photos", response_model=SessionResponse)
def meal_photo(identifier: str, data: MealPhotoInput,
               db=Depends(get_db), user=Depends(current_user)):
    write_lock(db)
    row = participant(db, identifier, user)
    require_friend(db, row.inviter_id, row.invitee_id)
    ticket = ticket_for(db, str(data.capture_ticket), user.id, "together", identifier)
    if ticket.target_id:
        return present(db, row, user)
    now = int(time.time())
    camera_session(db, identifier, user.id, now)
    previous = db.scalar(select(MealPhoto).where(MealPhoto.session_id == identifier,
                                                MealPhoto.owner_id == user.id))
    if previous and now - previous.created_at <= 600:
        raise HTTPException(409, "Your photo has already been submitted for this meal")
    key = save_image(data.image_base64, aspect_ratio=1)
    old_key = previous.media_key if previous else None
    if previous:
        photo = previous
        photo.media_key, photo.created_at = key, now
    else:
        photo = MealPhoto(id=str(uuid.uuid4()), session_id=row.id, owner_id=user.id,
                          media_key=key, created_at=now)
        db.add(photo)
    ticket.target_id = photo.id
    other = row.invitee_id if user.id == row.inviter_id else row.inviter_id
    try:
        db.flush()
        photos = list(db.scalars(select(MealPhoto).where(MealPhoto.session_id == identifier)))
        if len(photos) == 2 and all(now - p.created_at <= 600 for p in photos):
            row.status, row.completed_at = "completed", now
            # Preserve the legacy DB CHECK. Unverified test meals have NULL GPS proof;
            # the additive confirmation_mode permanently records their provenance.
            row.verification = "gps" if row.confirmation_mode == "gps" else None
            credit_completed(db, row, now)
            invalidate_target(db, "session", row.id, kind="meal_gps")
            invalidate_target(db, "session", row.id, kind="meal_photo")
            emit(db, other, user.id, "meal_completed", "session", row.id)
        else:
            emit(db, other, user.id, "meal_photo", "session", row.id, detail_id=photo.id)
        from app.modules.progression.interface import reconcile
        for participant_id in (row.inviter_id, row.invitee_id):
            reconcile(db, participant_id)
        db.commit()
    except Exception:
        db.rollback()
        delete_image(key)
        raise
    if old_key:
        delete_image(old_key)
    if row.status == "completed":
        receipts.clear(row)
    return present(db, row, user)


@router.get("/photos/{identifier}/image")
def meal_image(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    photo = db.get(MealPhoto, identifier)
    if photo is None:
        raise HTTPException(404, "Photo unavailable")
    row = participant(db, photo.session_id, user)
    require_friend(db, row.inviter_id, row.invitee_id)
    path = media_path(photo.media_key)
    if not path.is_file():
        raise HTTPException(404, "Photo unavailable")
    return FileResponse(path, media_type="image/jpeg")
