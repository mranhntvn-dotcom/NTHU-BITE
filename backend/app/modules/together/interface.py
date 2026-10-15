"""Module-facing activity visibility and camera eligibility."""
from fastapi import HTTPException
from sqlalchemy import and_, exists, or_, select

from app.core.config import settings
from app.modules.social.interface import are_friends, friends_expression
from app.modules.together.models import TogetherSession


def activity_expression(viewer, identifier, kind):
    participant = or_(TogetherSession.inviter_id == viewer, TogetherSession.invitee_id == viewer)
    partner = or_(
        and_(TogetherSession.inviter_id == viewer,
             friends_expression(viewer, TogetherSession.invitee_id)),
        and_(TogetherSession.invitee_id == viewer,
             friends_expression(viewer, TogetherSession.inviter_id)))
    return exists(select(TogetherSession.id).where(TogetherSession.id == identifier, participant,
        or_(~kind.in_(["memory", "meal_photo"]), partner)))


def camera_session(db, identifier, user_id, now):
    row = db.get(TogetherSession, identifier)
    if row is None or user_id not in (row.inviter_id, row.invitee_id):
        raise HTTPException(404, "Session unavailable")
    if not are_friends(db, row.inviter_id, row.invitee_id):
        raise HTTPException(403, "Accepted friendship is required")
    if row.confirmation_mode == "test" and settings.together_gps_enabled:
        raise HTTPException(409, "Dorm testing is disabled. Cancel and create a GPS meal")
    if (row.policy_version != 2 or row.status != "accepted" or row.gps_verified_at is None
            or now - row.gps_verified_at > 600):
        raise HTTPException(409, "Both people must confirm recently before taking photos")
    return row
