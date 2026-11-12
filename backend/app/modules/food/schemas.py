from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Diet = Literal["any", "vegetarian", "vegan"]
Tag = Literal["rice", "noodles", "soup", "light", "comfort"]
SortOption = Literal["id", "price_asc", "price_desc", "name"]
PlannerMode = Literal["balanced", "budget", "nutrition", "calories", "survival"]
MealSlot = Literal["breakfast", "lunch", "dinner", "snack"]


class CanteenResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    area: str
    description: str
    source: str
    is_demo: bool
    gps_enabled: bool = False


class ShopResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    canteen_id: int
    name: str
    source: str
    is_demo: bool
    floor: str | None = None
    today_hours: str | None = None  # "11:00-14:00, 17:00-20:00", "Closed today", or unknown
    open_now: bool | None = None  # Taiwan time; None when hours are unknown
    hours_note: str | None = None


class DishResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    canteen_id: int
    name: str
    description: str
    price_twd: int
    diet: Literal["omnivore", "vegetarian", "vegan"]
    tags: list[str]
    available: bool
    source: str
    is_demo: bool
    canteen: CanteenResponse
    kcal: int | None = None
    protein_g: float | None = None
    carb_g: float | None = None
    fat_g: float | None = None


class DishPage(BaseModel):
    items: list[DishResponse]
    total: int
    offset: int
    limit: int


class PlannerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    budget_twd: int = Field(ge=1, le=3000, strict=True)
    meals: int = Field(default=1, ge=1, le=3, strict=True)
    diet: Diet = "any"
    preferred_tags: list[Tag] = Field(default_factory=list, max_length=5)
    canteen_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    mode: PlannerMode = "balanced"
    target_kcal: int | None = Field(default=None, ge=100, le=5000, strict=True)
    # Named meals; when given they replace `meals` and one dish is planned per slot, in order.
    slots: list[Literal["breakfast", "lunch", "dinner"]] = Field(default_factory=list, max_length=3)


class PlanResponse(BaseModel):
    dishes: list[DishResponse]
    total_twd: int
    remaining_twd: int
    preference_matches: int
    total_kcal: int | None = None
    total_protein_g: float | None = None
    total_carb_g: float | None = None
    total_fat_g: float | None = None
    mode: PlannerMode = "balanced"
    explanation: str
    meal_slots: list[MealSlot] = Field(default_factory=list)


class PlannerResponse(BaseModel):
    budget_twd: int
    meals: int
    mode: PlannerMode = "balanced"
    options: list[PlanResponse]
    no_match_reason: str | None = None


class MealSlotItem(BaseModel):
    slot: MealSlot
    dish_id: int


class DailyPlanSaveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    plan_date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    budget_twd: int = Field(ge=1, le=3000, strict=True)
    dish_ids: list[int] = Field(min_length=1, max_length=6)
    mode: PlannerMode = "balanced"
    meal_slots: list[MealSlotItem] = Field(default_factory=list)


class DailyMealSlot(BaseModel):
    slot: str
    dish: DishResponse


class DailyPlanResponse(BaseModel):
    id: str
    plan_date: str
    budget_twd: int
    total_twd: int
    remaining_twd: int
    total_kcal: int | None
    total_protein_g: float | None
    total_carb_g: float | None
    total_fat_g: float | None
    mode: str
    dishes: list[DishResponse]
    meal_slots: list[DailyMealSlot]
    created_at: int
    updated_at: int


class DayScheduleSummary(BaseModel):
    date: str
    total_twd: int
    total_kcal: int | None
    meals_count: int
