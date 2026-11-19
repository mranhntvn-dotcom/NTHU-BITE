import time
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import and_, func, or_, select, update

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.interface import account_name
from app.modules.notifications.models import Notification
from app.modules.social.interface import (
    connection_activity_expression,
    post_activity_expression,
    reconnection_activity_expression,
    unblocked_expression,
)
from app.modules.together.interface import (
    activity_expression,
    community_activity_expression,
    party_invite_expression,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


def visible(user_id):
    ordinary = or_(
            and_(
                Notification.target_type.in_(["conversation", "group"]),
                community_activity_expression(
                    user_id, Notification.target_id, Notification.target_type
                ),
            ),
            and_(
                Notification.target_type == "post",
                post_activity_expression(user_id, Notification.target_id),
            ),
            and_(
                Notification.target_type == "session",
                activity_expression(user_id, Notification.target_id, Notification.kind),
            ),
            and_(
                Notification.target_type == "party",
                party_invite_expression(user_id, Notification.target_id),
            ),
            and_(
                Notification.target_type == "connection",
                connection_activity_expression(user_id, Notification.actor_id, Notification.kind),
            ),
        )
    return and_(Notification.recipient_id == user_id,
        Notification.actor_id != Notification.recipient_id,
        Notification.invalidated_at.is_(None), or_(
            and_(unblocked_expression(user_id, Notification.actor_id), ordinary),
            and_(Notification.target_type == "reconnection",
                 reconnection_activity_expression(user_id, Notification.actor_id))))


class Activity(BaseModel):
    id: int
    kind: str
    actor_name: str
    target_type: str
    target_id: str
    detail_id: str | None
    group_key: str
    created_at: int
    read_at: int | None


class UnreadTarget(BaseModel):
    target_type: str
    target_id: str
    kind: str
    count: int


class Summary(BaseModel):
    total: int
    social: int
    together: int
    incoming: int
    watermark: int
    targets: list[UnreadTarget]


class ActivityPage(BaseModel):
    items: list[Activity]
    next_cursor: int | None
    watermark: int


def summary(db, user_id):
    # sqlite3 defers BEGIN for SELECTs; take one explicit read snapshot for all counts.
    connection = db.connection()
    if not connection.connection.driver_connection.in_transaction:
        connection.exec_driver_sql("BEGIN")
    condition = visible(user_id)
    counts = dict(
        db.execute(
            select(Notification.group_key, func.count())
            .where(condition, Notification.read_at.is_(None))
            .group_by(Notification.group_key)
        ).all()
    )
    targets = db.execute(
        select(Notification.target_type, Notification.target_id, Notification.kind, func.count())
        .where(condition, Notification.read_at.is_(None))
        .group_by(Notification.target_type, Notification.target_id, Notification.kind)
        .order_by(func.max(Notification.id).desc())
    ).all()
    watermark = db.scalar(select(func.max(Notification.id)).where(condition)) or 0
    incoming = (
        db.scalar(
            select(func.count())
            .select_from(Notification)
            .where(condition, Notification.read_at.is_(None), Notification.kind == "friend_request")
        )
        or 0
    )
    return Summary(
        total=sum(counts.values()),
        social=counts.get("social", 0),
        together=counts.get("together", 0),
        incoming=incoming,
        watermark=watermark,
        targets=[
            UnreadTarget(target_type=t, target_id=i, kind=k, count=n) for t, i, k, n in targets
        ],
    )


@router.get("/summary", response_model=Summary)
def counts(db=Depends(get_db), user=Depends(current_user)):
    return summary(db, user.id)


@router.get("", response_model=ActivityPage)
def activity(
    db=Depends(get_db),
    user=Depends(current_user),
    cursor: int | None = Query(None, gt=0, le=2**63 - 1),
    after: int | None = Query(None, ge=0, le=2**63 - 1),
    unread_only: bool = False,
    limit: int = Query(20, ge=1, le=50),
):
    connection = db.connection()
    if not connection.connection.driver_connection.in_transaction:
        connection.exec_driver_sql("BEGIN")
    watermark = db.scalar(select(func.max(Notification.id)).where(visible(user.id))) or 0
    filters = [visible(user.id), Notification.id <= watermark]
    if cursor is not None:
        filters.append(Notification.id < cursor)
    if after is not None:
        filters.append(Notification.id > after)
    if unread_only:
        filters.append(Notification.read_at.is_(None))
    # after is used by foreground delivery; consume oldest first without losing bursts.
    ordering = Notification.id.asc() if after is not None else Notification.id.desc()
    rows = list(
        db.scalars(select(Notification).where(*filters).order_by(ordering).limit(limit + 1))
    )
    more = len(rows) > limit
    rows = rows[:limit]
    return ActivityPage(
        items=[
            Activity(
                id=r.id,
                kind=r.kind,
                actor_name=account_name(db, r.actor_id),
                target_type=r.target_type,
                target_id=r.target_id,
                detail_id=r.detail_id,
                group_key=r.group_key,
                created_at=r.created_at,
                read_at=r.read_at,
            )
            for r in rows
        ],
        next_cursor=rows[-1].id if more else None,
        watermark=watermark,
    )


class ReadInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ids: list[Annotated[int, Field(gt=0, le=2**63 - 1, strict=True)]] = Field(
        min_length=1, max_length=100
    )


class ReadAllInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    watermark: int = Field(ge=0, le=2**63 - 1, strict=True)
    group: Literal["social", "together"] | None = None


class ReadTargetInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target_type: str = Field(min_length=1, max_length=16, strict=True)
    target_id: str = Field(min_length=1, max_length=100, strict=True)


@router.post("/read-target", response_model=Summary)
def mark_target(data: ReadTargetInput, db=Depends(get_db), user=Depends(current_user)):
    db.execute(
        update(Notification)
        .where(
            visible(user.id),
            Notification.target_type == data.target_type,
            Notification.target_id == data.target_id,
            Notification.read_at.is_(None),
        )
        .values(read_at=int(time.time()))
        .execution_options(synchronize_session=False)
    )
    db.commit()
    return summary(db, user.id)


@router.post("/read", response_model=Summary)
def mark(data: ReadInput, db=Depends(get_db), user=Depends(current_user)):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    for row in db.scalars(
        select(Notification).where(
            visible(user.id), Notification.id.in_(data.ids), Notification.read_at.is_(None)
        )
    ):
        row.read_at = int(time.time())
    db.commit()
    return summary(db, user.id)


@router.post("/read-all", response_model=Summary)
def mark_all(data: ReadAllInput, db=Depends(get_db), user=Depends(current_user)):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    conditions = [
        visible(user.id),
        Notification.id <= data.watermark,
        Notification.read_at.is_(None),
    ]
    if data.group:
        conditions.append(Notification.group_key == data.group)
    for row in db.scalars(select(Notification).where(*conditions)):
        row.read_at = int(time.time())
    db.commit()
    return summary(db, user.id)
