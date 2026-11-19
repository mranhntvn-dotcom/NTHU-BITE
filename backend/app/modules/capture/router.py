import time
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, model_validator
from sqlalchemy import delete, func, select

from app.core.database import get_db
from app.core.security import current_user
from app.modules.capture.interface import issue
from app.modules.capture.models import CaptureTicket
from app.modules.together.interface import camera_session

router = APIRouter(prefix="/capture", tags=["capture"])


class CaptureInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    purpose: Literal["blog", "question", "together"]
    session_id: UUID | None = None

    @model_validator(mode="after")
    def session_matches(self):
        if (self.purpose == "together") != (self.session_id is not None):
            raise ValueError("Only Together captures require a session_id")
        return self


class CaptureResponse(BaseModel):
    id: str
    expires_at: int


@router.post("/tickets", response_model=CaptureResponse, status_code=201)
def create(data: CaptureInput, db=Depends(get_db), user=Depends(current_user)):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    now = int(time.time())
    db.execute(delete(CaptureTicket).where(CaptureTicket.user_id == user.id,
        CaptureTicket.target_id.is_(None), CaptureTicket.expires_at < now))
    count = db.scalar(select(func.count()).select_from(CaptureTicket).where(
        CaptureTicket.user_id == user.id, CaptureTicket.target_id.is_(None)))
    if count >= 20:
        raise HTTPException(429, "Too many open camera sessions. Try again in ten minutes")
    identifier = str(data.session_id) if data.session_id else None
    if identifier:
        camera_session(db, identifier, user.id, now)
    row = issue(db, user.id, data.purpose, identifier)
    db.commit()
    return CaptureResponse(id=row.id, expires_at=row.expires_at)
