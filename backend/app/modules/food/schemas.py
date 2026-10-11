from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Diet = Literal["any", "vegetarian", "vegan"]
Tag = Literal["rice", "noodles", "soup", "light", "comfort"]


class CanteenResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    area: str
    description: str
    source: str
    is_demo: bool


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


class PlanResponse(BaseModel):
    dishes: list[DishResponse]
    total_twd: int
    remaining_twd: int
    preference_matches: int
    explanation: str


class PlannerResponse(BaseModel):
    budget_twd: int
    meals: int
    options: list[PlanResponse]
    no_match_reason: str | None = None
