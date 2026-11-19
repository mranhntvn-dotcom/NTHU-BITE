"""Transactional notification producers. The caller owns commit/rollback."""

import time

from sqlalchemy import and_, or_, update

from app.modules.notifications.models import Notification


def emit(db, recipient, actor, kind, target_type, target_id, *, detail_id=None):
    if recipient == actor:
        return
    from app.modules.auth.customization import preferences_for

    together = target_type in ("session", "conversation", "group", "reconnection")
    # Essential consent requests remain available even when social updates are muted.
    preferences = preferences_for(db, recipient)
    if target_type != "reconnection" and not preferences[
        "together_notifications" if together else "social_notifications"
    ]:
        return
    db.add(
        Notification(
            recipient_id=recipient,
            actor_id=actor,
            kind=kind,
            target_type=target_type,
            target_id=str(target_id),
            detail_id=detail_id,
            group_key="together"
            if target_type in ("session", "conversation", "group", "reconnection")
            else "social",
            created_at=int(time.time()),
        )
    )


def invalidate_pair(db, first, second, *, albums_only=False):
    condition = or_(and_(Notification.recipient_id == first, Notification.actor_id == second),
                    and_(Notification.recipient_id == second, Notification.actor_id == first))
    if albums_only:
        condition = and_(condition, Notification.kind.in_(["memory", "meal_photo"]))
    db.execute(update(Notification).where(condition, Notification.invalidated_at.is_(None))
               .values(invalidated_at=int(time.time())))


def invalidate_target(db, target_type, target_id, *, kind=None, actor=None, detail_id=None):
    condition = and_(Notification.target_type == target_type,
                     Notification.target_id == str(target_id))
    if kind:
        condition = and_(condition, Notification.kind == kind)
    if actor:
        condition = and_(condition, Notification.actor_id == actor)
    if detail_id:
        condition = and_(condition, Notification.detail_id == detail_id)
    db.execute(update(Notification).where(condition).values(invalidated_at=int(time.time())))


def invalidate_connection(db, first, second, *, kind=None):
    condition = and_(Notification.target_type == "connection", or_(
        and_(Notification.recipient_id == first, Notification.actor_id == second),
        and_(Notification.recipient_id == second, Notification.actor_id == first)))
    if kind:
        condition = and_(condition, Notification.kind == kind)
    db.execute(update(Notification).where(condition).values(invalidated_at=int(time.time())))


def invalidate_reconnection(db, owner, recipient):
    db.execute(update(Notification).where(Notification.target_type == "reconnection",
        Notification.actor_id == owner, Notification.recipient_id == recipient)
        .values(invalidated_at=int(time.time())))


def emit_progress(db, user_id, kind, target_id):
    """Server reward notifications may target their owner; caller owns the transaction."""
    db.add(Notification(
        recipient_id=user_id, actor_id=user_id, kind=kind, target_type="progress",
        target_id=str(target_id), detail_id=None, group_key="social",
        created_at=int(time.time()),
    ))
