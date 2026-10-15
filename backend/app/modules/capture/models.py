from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CaptureTicket(Base):
    __tablename__ = "capture_tickets"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    purpose: Mapped[str] = mapped_column(String(12))
    session_id: Mapped[str | None] = mapped_column(ForeignKey("together_sessions.id"))
    expires_at: Mapped[int] = mapped_column(Integer)
    target_id: Mapped[str | None] = mapped_column(String(36))
