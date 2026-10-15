from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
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
    location: Mapped["CanteenLocation | None"] = relationship(lazy="joined", uselist=False)

    @property
    def gps_enabled(self) -> bool:
        return self.location is not None


class CanteenLocation(Base):
    __tablename__ = "canteen_locations"
    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90"),
        CheckConstraint("longitude BETWEEN -180 AND 180"),
        CheckConstraint("radius_m BETWEEN 30 AND 300"),
    )
    canteen_id: Mapped[int] = mapped_column(ForeignKey("canteens.id"), primary_key=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    radius_m: Mapped[int] = mapped_column(Integer)
    source: Mapped[str] = mapped_column(String(500))


class Shop(Base):
    __tablename__ = "food_shops"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canteen_id: Mapped[int] = mapped_column(ForeignKey("canteens.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    source: Mapped[str] = mapped_column(String(500))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False)


class DishNutrition(Base):
    __tablename__ = "dish_nutritions"
    __table_args__ = (
        CheckConstraint("kcal BETWEEN 1 AND 5000", name="ck_dish_nutritions_kcal"),
        CheckConstraint("protein_g >= 0", name="ck_dish_nutritions_protein"),
        CheckConstraint("carb_g >= 0", name="ck_dish_nutritions_carb"),
        CheckConstraint("fat_g >= 0", name="ck_dish_nutritions_fat"),
        CheckConstraint("is_demo IN (0, 1)", name="ck_dish_nutritions_demo"),
    )
    dish_id: Mapped[int] = mapped_column(
        ForeignKey("dishes.id", ondelete="CASCADE"), primary_key=True
    )
    kcal: Mapped[int] = mapped_column(Integer)
    protein_g: Mapped[float] = mapped_column(Float)
    carb_g: Mapped[float] = mapped_column(Float)
    fat_g: Mapped[float] = mapped_column(Float)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")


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
    nutrition: Mapped[DishNutrition | None] = relationship(lazy="joined", uselist=False)

    @property
    def kcal(self) -> int | None:
        return self.nutrition.kcal if self.nutrition else None

    @property
    def protein_g(self) -> float | None:
        return self.nutrition.protein_g if self.nutrition else None

    @property
    def carb_g(self) -> float | None:
        return self.nutrition.carb_g if self.nutrition else None

    @property
    def fat_g(self) -> float | None:
        return self.nutrition.fat_g if self.nutrition else None


class DailyPlan(Base):
    __tablename__ = "daily_plans"
    __table_args__ = (
        UniqueConstraint("user_id", "plan_date", name="uq_daily_plans_user_date"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    plan_date: Mapped[str] = mapped_column(String(10), index=True)
    budget_twd: Mapped[int] = mapped_column(Integer)
    total_twd: Mapped[int] = mapped_column(Integer)
    total_kcal: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_protein_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_carb_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_fat_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    mode: Mapped[str] = mapped_column(String(32), default="balanced", server_default="balanced")
    meal_slots: Mapped[list[dict]] = mapped_column(JSON, default=list, server_default="[]")
    created_at: Mapped[int] = mapped_column(Integer)
    updated_at: Mapped[int] = mapped_column(Integer)
