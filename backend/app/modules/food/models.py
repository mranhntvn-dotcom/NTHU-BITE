from sqlalchemy import JSON, Boolean, CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Canteen(Base):
    __tablename__ = "canteens"
    __table_args__ = (
        CheckConstraint("length(trim(name)) BETWEEN 1 AND 100", name="ck_canteens_name"),
        CheckConstraint("length(trim(source)) BETWEEN 1 AND 300", name="ck_canteens_source"),
        CheckConstraint("is_demo IN (0, 1)", name="ck_canteens_demo"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    area: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(300), default="", server_default="")
    source: Mapped[str] = mapped_column(String(300))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")


class Dish(Base):
    __tablename__ = "dishes"
    __table_args__ = (
        CheckConstraint(
            "typeof(price_twd) = 'integer' AND price_twd BETWEEN 1 AND 3000",
            name="ck_dishes_price",
        ),
        CheckConstraint("diet IN ('omnivore', 'vegetarian', 'vegan')", name="ck_dishes_diet"),
        CheckConstraint("length(trim(name)) BETWEEN 1 AND 100", name="ck_dishes_name"),
        CheckConstraint("length(trim(source)) BETWEEN 1 AND 300", name="ck_dishes_source"),
        CheckConstraint("is_demo IN (0, 1)", name="ck_dishes_demo"),
        CheckConstraint("available IN (0, 1)", name="ck_dishes_available"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canteen_id: Mapped[int] = mapped_column(
        ForeignKey("canteens.id", ondelete="RESTRICT"), index=True
    )
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(300), default="", server_default="")
    price_twd: Mapped[int] = mapped_column(Integer)
    diet: Mapped[str] = mapped_column(String(16))
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, server_default="[]")
    available: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    source: Mapped[str] = mapped_column(String(300))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    canteen: Mapped[Canteen] = relationship(lazy="joined")
