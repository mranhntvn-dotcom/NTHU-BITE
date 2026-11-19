"""Capacity-safe meal-party lobby; attendance is self-declared, not GPS proof."""

import secrets
import time
import uuid
from datetime import date, datetime, timedelta
from datetime import time as daytime
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import exists, select

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.interface import account_name, visible_avatar_path
from app.modules.club.avatar_catalog import Appearance
from app.modules.club.wardrobe import public_appearance
from app.modules.food.interface import venue
from app.modules.notifications.interface import emit
from app.modules.social.interface import are_friends, blocked, can_view_profile
from app.modules.together.community import members
from app.modules.together.community_models import Conversation, Member
from app.modules.together.matching import lock
from app.modules.together.party_models import Party, PartyAttendance, PartyInvite

router = APIRouter(prefix="/together/parties", tags=["meal-parties"])


class PartyInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=60)
    note: str = Field(default="", max_length=240)
    canteen_id: int = Field(ge=1, strict=True)
    scheduled_at: int = Field(strict=True)
    capacity: int = Field(default=4, ge=2, le=5, strict=True)
    client_key: str = Field(min_length=8, max_length=64)
    visibility: Literal["public", "private"] = "public"


class CodeInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    code: str = Field(min_length=6, max_length=6, pattern=r"^[A-Za-z0-9]{6}$")


class InviteInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    user_ids: list[uuid.UUID] = Field(min_length=1, max_length=5)


class MemberPreview(BaseModel):
    display_name: str
    avatar_path: str | None


class LobbyMember(MemberPreview):
    user_id: str
    host: bool
    me: bool
    checked_in: bool
    appearance: Appearance


class LobbySeat(BaseModel):
    index: int
    member: LobbyMember | None


class PartyLobby(BaseModel):
    party_id: str
    title: str
    canteen_name: str
    scheduled_at: int
    capacity: int
    status: str
    attendance_state: str
    seats: list[LobbySeat]


class TimeDay(BaseModel):
    date: str
    label: str


class TimeSlot(BaseModel):
    time: str
    meal: Literal['lunch', 'dinner']


class TimeOptions(BaseModel):
    days: list[TimeDay]
    slots: list[TimeSlot]


class PartyResponse(BaseModel):
    id: str
    title: str
    note: str
    canteen_id: int
    canteen_name: str
    scheduled_at: int
    capacity: int
    member_count: int
    joined: bool
    own: bool
    checked_in: bool
    status: str
    conversation_id: str | None
    host_name: str = ""
    host_avatar_path: str | None = None
    attendance_state: str = "not_open"
    joinable: bool = False
    members_preview: list[MemberPreview] = Field(default_factory=list)
    visibility: str = "public"
    invited: bool = False
    room_code: str | None = None


class PartyPage(BaseModel):
    items: list[PartyResponse]
    next_offset: int | None


CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def new_room_code(db):
    while True:
        code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))
        if db.scalar(select(Party.id).where(Party.room_code == code)) is None:
            return code


def reachable(db, row, viewer):
    """Profile and block rules that apply to every table, public or private."""
    return can_view_profile(db, viewer, row.owner_id) and all(
        not blocked(db, viewer, m.user_id) for m in members(db, row.conversation_id)
    )


def permitted(db, row, viewer):
    # A private table is visible only to its members (past or present) and invited people.
    return reachable(db, row, viewer) and (
        row.visibility == "public"
        or db.get(Member, (row.conversation_id, viewer)) is not None
        or db.get(PartyInvite, (row.id, viewer)) is not None
    )


def present(db, row, viewer):
    people = ordered_members(db, row)
    joined = any(m.user_id == viewer for m in people)
    return dict(
        members_preview=[{'display_name': account_name(db, m.user_id),
                          'avatar_path': visible_avatar_path(db, viewer, m.user_id)}
                         for m in people[:5]] if joined else [],
        host_name=account_name(db, row.owner_id),
        host_avatar_path=visible_avatar_path(db, viewer, row.owner_id),
        attendance_state=('cancelled' if row.status != 'open' else
            'recorded' if db.get(PartyAttendance, (row.id, viewer)) else
            'not_open' if int(time.time()) < row.scheduled_at - 1800 else
            'open' if int(time.time()) <= row.scheduled_at + 7200 else 'closed'),
        joinable=row.status == 'open' and row.scheduled_at >= int(time.time()) - 1800
            and len(people) < row.capacity,
        id=row.id,
        title=row.title,
        note=row.note,
        canteen_id=row.canteen_id,
        canteen_name=venue(db, row.canteen_id).name,
        scheduled_at=row.scheduled_at,
        capacity=row.capacity,
        member_count=len(people),
        joined=joined,
        own=row.owner_id == viewer,
        checked_in=db.get(PartyAttendance, (row.id, viewer)) is not None,
        status=row.status,
        conversation_id=row.conversation_id if joined else None,
        visibility=row.visibility,
        invited=not joined and db.get(PartyInvite, (row.id, viewer)) is not None,
        room_code=row.room_code if joined else None,
    )


def require_party(db, identifier, viewer):
    row = db.get(Party, str(identifier))
    if row is None or not permitted(db, row, viewer):
        raise HTTPException(404, "Table unavailable")
    return row


def ordered_members(db, row):
    return sorted(members(db, row.conversation_id),
                  key=lambda m: (m.user_id != row.owner_id, m.joined_at, m.user_id))


@router.get('/time-options', response_model=TimeOptions)
def time_options(day: date | None = Query(None, alias='date'),
                 user=Depends(current_user)):
    now = datetime.fromtimestamp(time.time(), ZoneInfo('Asia/Taipei'))
    days = [now.date() + timedelta(days=n) for n in range(7)]
    selected = day or days[0]
    if selected not in days:
        raise HTTPException(422, 'Choose a date in the next seven Taiwan days')
    slots = []
    # Usual campus meal windows keep the picker short: lunch 11:00-13:30, dinner 17:00-20:00.
    for hour, minute in [(h, m) for h in range(11, 14) for m in (0, 30)] + \
            [(h, m) for h in range(17, 21) for m in (0, 30) if (h, m) != (20, 30)]:
        candidate = datetime.combine(selected, daytime(hour, minute), now.tzinfo)
        if candidate > now and candidate.timestamp() <= now.timestamp() + 7 * 86400:
            slots.append({'time': candidate.strftime('%H:%M'),
                          'meal': 'lunch' if hour < 16 else 'dinner'})
    return {'days': [{'date': d.isoformat(),
                      'label': 'Today' if n == 0 else 'Tomorrow' if n == 1
                      else d.strftime('%A, %b %d')} for n, d in enumerate(days)],
            'slots': slots}


@router.get('/overview')
def overview(db=Depends(get_db), user=Depends(current_user)):
    now = int(time.time())
    joined = exists(select(Member.user_id).where(Member.conversation_id == Party.conversation_id,
        Member.user_id == user.id, Member.left_at.is_(None)))
    rows = [r for r in db.scalars(select(Party).where(joined, Party.status == 'open',
        Party.scheduled_at >= now - 7200).order_by(Party.scheduled_at, Party.id))
        if permitted(db, r, user.id)]
    return {'next_meal': present(db, rows[0], user.id) if rows else None,
            'upcoming_count': len(rows), 'server_time': now}


@router.get('', response_model=PartyPage)
def lobby(canteen_id: int | None = Query(None, ge=1),
          offset: int = Query(0, ge=0, le=10000),
          scope: Literal['explore', 'mine'] = 'explore',
          state: Literal['upcoming', 'history'] = 'upcoming',
          day: date | None = Query(None, alias='date'),
          meal: Literal['any', 'lunch', 'dinner'] = 'any',
          db=Depends(get_db), user=Depends(current_user)):
    if canteen_id is not None and canteen_id > 2**63 - 1:
        raise HTTPException(422, "Canteen unavailable")
    now = int(time.time())
    query = select(Party)
    if scope == 'mine':
        member = exists(select(Member.user_id).where(
            Member.conversation_id == Party.conversation_id, Member.user_id == user.id,
            *([] if state == 'history' else [Member.left_at.is_(None)])))
        query = query.where(member)
    if state == 'upcoming':
        query = query.where(
            Party.status == 'open',
            Party.scheduled_at >= now - (7200 if scope == 'mine' else 1800))
    else:
        if scope != 'mine':
            raise HTTPException(422, 'History is available in My plans only')
        query = query.where((Party.status == 'cancelled') | (Party.scheduled_at < now - 7200))
    if canteen_id:
        query = query.where(Party.canteen_id == canteen_id)
    if day:
        start = datetime.combine(day, daytime(), ZoneInfo('Asia/Taipei'))
        # date.max is valid input, but constructing the following day overflows.
        end = (int((start + timedelta(days=1)).timestamp()) if day < date.max
               else int(start.timestamp()) + 86400)
        query = query.where(Party.scheduled_at >= int(start.timestamp()),
                            Party.scheduled_at < end)
    visible = []
    for row in db.scalars(query.order_by(
            Party.scheduled_at.desc() if state == 'history' else Party.scheduled_at, Party.id)):
        hour = datetime.fromtimestamp(row.scheduled_at, ZoneInfo('Asia/Taipei')).hour
        if meal == 'lunch' and not 10 <= hour < 16:
            continue
        if meal == 'dinner' and not 16 <= hour < 23:
            continue
        if permitted(db, row, user.id):
            visible.append(row)
        if len(visible) >= offset + 21:
            break
    return {'items': [present(db, r, user.id) for r in visible[offset:offset + 20]],
            'next_offset': offset + 20 if len(visible) > offset + 20 else None}


@router.get('/{identifier}', response_model=PartyResponse)
def details(identifier: uuid.UUID, db=Depends(get_db), user=Depends(current_user)):
    return present(db, require_party(db, identifier, user.id), user.id)


@router.get('/{identifier}/lobby', response_model=PartyLobby)
def party_lobby(identifier: uuid.UUID, db=Depends(get_db), user=Depends(current_user)):
    row = require_party(db, identifier, user.id)
    people = ordered_members(db, row)
    if not any(m.user_id == user.id for m in people):
        raise HTTPException(404, 'Table unavailable')
    people_by_seat = {}
    next_seat = 1
    for member in people:
        index = 0 if member.user_id == row.owner_id else next_seat
        if member.user_id != row.owner_id:
            next_seat += 1
        people_by_seat[index] = {
            'user_id': member.user_id, 'display_name': account_name(db, member.user_id),
            'avatar_path': visible_avatar_path(db, user.id, member.user_id),
            'host': member.user_id == row.owner_id, 'me': member.user_id == user.id,
            'checked_in': db.get(PartyAttendance, (row.id, member.user_id)) is not None,
            'appearance': public_appearance(db, member.user_id),
        }
    return {'party_id': row.id, 'title': row.title,
            'canteen_name': venue(db, row.canteen_id).name, 'scheduled_at': row.scheduled_at,
            'capacity': row.capacity, 'status': row.status,
            'attendance_state': present(db, row, user.id)['attendance_state'],
            'seats': [{'index': i, 'member': people_by_seat.get(i)} for i in range(row.capacity)]}


@router.post("", response_model=PartyResponse, status_code=201)
def create(data: PartyInput, db=Depends(get_db), user=Depends(current_user)):
    if data.canteen_id > 2**63 - 1:
        raise HTTPException(422, "Canteen unavailable")
    lock(db)
    old = db.scalar(
        select(Party).where(Party.owner_id == user.id, Party.client_key == data.client_key)
    )
    if old:
        if any(getattr(old, name) != value for name, value in data.model_dump().items()):
            raise HTTPException(409, "This retry key was already used for a different table")
        return present(db, old, user.id)
    now = int(time.time())
    if not now <= data.scheduled_at <= now + 7 * 86400:
        raise HTTPException(422, "Choose a time in the next seven days")
    venue(db, data.canteen_id)
    chat = Conversation(
        id=str(uuid.uuid4()),
        kind="group",
        name=data.title,
        owner_id=user.id,
        status="active",
        created_at=now,
    )
    db.add(chat)
    db.flush()
    db.add(Member(conversation_id=chat.id, user_id=user.id, role="owner", joined_at=now))
    row = Party(
        id=str(uuid.uuid4()),
        conversation_id=chat.id,
        owner_id=user.id,
        created_at=now,
        status="open",
        room_code=new_room_code(db),
        **data.model_dump(),
    )
    db.add(row)
    db.commit()
    return present(db, row, user.id)


def join(db, row, viewer):
    own = db.get(Member, (row.conversation_id, viewer))
    now = int(time.time())
    if row.status != "open" or row.scheduled_at < now - 1800:
        raise HTTPException(409, "This table is no longer accepting members")
    if own is not None and own.left_at is None:
        return
    if len(members(db, row.conversation_id)) >= row.capacity:
        raise HTTPException(409, "This table is full")
    if own:
        own.left_at = None
        own.joined_at = now
    else:
        db.add(Member(conversation_id=row.conversation_id, user_id=viewer, role="member",
                      joined_at=now))
    db.execute(PartyInvite.__table__.delete().where(
        PartyInvite.party_id == row.id, PartyInvite.user_id == viewer))


@router.post("/join-by-code", response_model=PartyResponse)
def join_by_code(data: CodeInput, db=Depends(get_db), user=Depends(current_user)):
    """The room code is the key to a private table; anyone holding it may take a free seat."""
    lock(db)
    row = db.scalar(select(Party).where(Party.room_code == data.code.upper()))
    if row is None or not reachable(db, row, user.id):
        raise HTTPException(404, "No table matches this code")
    join(db, row, user.id)
    db.commit()
    return present(db, row, user.id)


@router.post("/{identifier}/invites", response_model=PartyResponse)
def invite(identifier: uuid.UUID, data: InviteInput, db=Depends(get_db),
           user=Depends(current_user)):
    """Members invite their friends; an invitation makes a private table visible to them."""
    lock(db)
    row = require_party(db, identifier, user.id)
    own = db.get(Member, (row.conversation_id, user.id))
    if own is None or own.left_at is not None:
        raise HTTPException(404, "Table unavailable")
    if row.status != "open" or row.scheduled_at < int(time.time()) - 1800:
        raise HTTPException(409, "This table is no longer accepting members")
    seated = {m.user_id for m in members(db, row.conversation_id)}
    for target in dict.fromkeys(str(value) for value in data.user_ids):
        if not are_friends(db, user.id, target) or blocked(db, user.id, target):
            raise HTTPException(403, "You can invite only your friends")
        if target in seated or db.get(PartyInvite, (row.id, target)) is not None:
            continue
        db.add(PartyInvite(party_id=row.id, user_id=target, inviter_id=user.id,
                           created_at=int(time.time())))
        emit(db, target, user.id, "table_invite", "party", row.id)
    db.commit()
    return present(db, row, user.id)


@router.post("/{identifier}/{action}", response_model=PartyResponse)
def act(identifier: uuid.UUID, action: str, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    row = require_party(db, identifier, user.id)
    own = db.get(Member, (row.conversation_id, user.id))
    active = own is not None and own.left_at is None
    now = int(time.time())
    if action == "join":
        join(db, row, user.id)
    elif action == "leave":
        if row.owner_id == user.id:
            raise HTTPException(409, "The host must cancel the table instead")
        if active:
            own.left_at = now
    elif action == "cancel":
        if row.owner_id != user.id:
            raise HTTPException(403, "Only the host can cancel this table")
        row.status = "cancelled"
    elif action == "check-in":
        if not active:
            raise HTTPException(404, "Table unavailable")
        if row.status != "open" or not row.scheduled_at - 1800 <= now <= row.scheduled_at + 7200:
            raise HTTPException(409, "Check in from 30 minutes before to two hours after the meal")
        if db.get(PartyAttendance, (row.id, user.id)) is None:
            db.add(PartyAttendance(party_id=row.id, user_id=user.id, checked_at=now))
    else:
        raise HTTPException(404, "Unknown table action")
    db.commit()
    return present(db, row, user.id)
