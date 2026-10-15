import time
import uuid

from fastapi import HTTPException

from app.modules.capture.models import CaptureTicket


def ticket_for(db, identifier, user_id, purpose, session_id=None):
    row = db.get(CaptureTicket, identifier)
    if (row is None or row.user_id != user_id or row.purpose != purpose
            or row.session_id != session_id):
        raise HTTPException(422, "Open the in-app camera for a new capture")
    if row.target_id is None and row.expires_at < int(time.time()):
        raise HTTPException(409, "Camera session expired. Open the camera and retake the photo")
    return row


def issue(db, user_id, purpose, session_id=None):
    now = int(time.time())
    row = CaptureTicket(id=str(uuid.uuid4()), user_id=user_id, purpose=purpose,
                        session_id=session_id, expires_at=now + 600)
    db.add(row)
    return row
