from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MealLogInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    client_key: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    dish_id: int = Field(ge=1, le=2**63 - 1)
    meal_date: date
    actual_spend_twd: int | None = Field(default=None, ge=0, le=100000, strict=True)


class Preferences(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    faculty: str | None = Field(default=None, max_length=80)
    leaderboard_opt_in: bool = False

    @field_validator("faculty")
    @classmethod
    def tidy_faculty(cls, value):
        return " ".join(value.split()) or None if value else None


class MealSnapshot(BaseModel):
    dish_id: int
    dish_name: str
    canteen_id: int
    canteen_name: str
    price_twd: int
    calories_kcal: int | None
    protein_g: float | None
    carbs_g: float | None
    fat_g: float | None
    nutrition_source: str | None


class MealLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    client_key: str
    dish_id: int
    meal_date: str
    actual_spend_twd: int | None
    snapshot: MealSnapshot
    created_at: int


class MealPage(BaseModel):
    items: list[MealLogResponse]


class Summary(BaseModel):
    meal_count: int
    actual_spend_twd: int | None
    spend_coverage: int
    catalog_estimate_twd: int
    known_kcal: int | None
    total_kcal: int | None
    nutrition_coverage: int


class Trend(Summary):
    date: str


class HeatmapCell(BaseModel):
    canteen_id: int
    canteen_name: str
    meal_count: int
    days: list[dict[str, str | int]]


class Badge(BaseModel):
    id: str
    name: str
    description: str


class ClubStats(Summary):
    period: Literal["week", "month"]
    start_date: str
    end_date: str
    cp: int
    level: int
    next_level_cp: int
    badges: list[Badge]
    trend: list[Trend]
    heatmap: list[HeatmapCell]


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: str
    display_name: str
    faculty: str | None
    cp: int
    level: int
    is_self: bool


class Leaderboard(BaseModel):
    scope: Literal["campus", "faculty"]
    faculty: str | None
    items: list[LeaderboardEntry]
