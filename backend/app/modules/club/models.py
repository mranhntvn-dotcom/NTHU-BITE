from sqlalchemy import JSON, Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MealLog(Base):
    __tablename__ = "club_meal_logs"
    __table_args__ = (
        UniqueConstraint("user_id", "client_key", name="uq_club_meal_retry"),
        CheckConstraint("actual_spend_twd IS NULL OR actual_spend_twd BETWEEN 0 AND 100000"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    client_key: Mapped[str] = mapped_column(String(64))
    dish_id: Mapped[int] = mapped_column(ForeignKey("dishes.id"))
    meal_date: Mapped[str] = mapped_column(String(10), index=True)
    actual_spend_twd: Mapped[int | None] = mapped_column(Integer, nullable=True)
    snapshot: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[int] = mapped_column(Integer)
    deleted: Mapped[bool] = mapped_column(Boolean, default=False)


class ClubPreference(Base):
    __tablename__ = "club_preferences"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    faculty: Mapped[str | None] = mapped_column(String(80), nullable=True)
    leaderboard_opt_in: Mapped[bool] = mapped_column(Boolean, default=False)
