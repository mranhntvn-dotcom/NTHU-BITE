from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = {"sqlite_autoincrement": True}
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipient_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    actor_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(40))
    target_type: Mapped[str] = mapped_column(String(16))
    target_id: Mapped[str] = mapped_column(String(100))
    detail_id: Mapped[str | None] = mapped_column(String(36))
    group_key: Mapped[str] = mapped_column(String(12))
    created_at: Mapped[int] = mapped_column(Integer)
    read_at: Mapped[int | None] = mapped_column(Integer)
    invalidated_at: Mapped[int | None] = mapped_column(Integer)
