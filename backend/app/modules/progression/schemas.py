"""Frozen progression v1 payloads."""

from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, StrictBool

# Catalog/rules keep their internal display names; API enums are always lowercase.
Rarity = Annotated[
    Literal["common", "rare", "epic", "legendary", "seasonal"],
    BeforeValidator(lambda value: value.lower() if isinstance(value, str) else value),
]
Tier = Literal["none", "paper", "gold"]


class StrictInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Unlock(BaseModel):
    key: str
    label: str
    rarity: Rarity
    source_text: str


class SeenInput(StrictInput):
    keys: list[Annotated[str, Field(min_length=1, max_length=100)]] = Field(max_length=100)


class Count(BaseModel):
    unlocked: int
    total: int


class Season(BaseModel):
    id: str
    xp: int
    tier: int


class StampCount(BaseModel):
    dishes: int
    venues: int
    gold: int


class Daily(BaseModel):
    claimed_today: bool
    day: int
    coins_today: int


class DailyClaim(BaseModel):
    day: int
    coins: int
    streak: int
    next_claim_date: str


class ShopItem(BaseModel):
    key: str
    item: str
    color: str
    label: str
    rarity: Rarity
    price_coins: int
    owned: bool
    icon: str


class Shop(BaseModel):
    date: str
    refreshes_at: int
    items: list[ShopItem]


class Progress(BaseModel):
    level: int
    xp: int
    xp_into_level: int
    xp_for_next_level: int
    coins: int
    season: Season
    stamps: StampCount
    collection: Count
    daily: "Daily"
    unseen_unlocks: list[Unlock]


class Reward(BaseModel):
    xp: int
    coins: int


class Quest(BaseModel):
    id: str
    period: Literal["daily", "weekly"]
    title: str
    description: str
    progress: int
    target: int
    status: Literal["active", "completed", "claimed"]
    reward: Reward


class Resets(BaseModel):
    daily: int
    weekly: int


class Quests(BaseModel):
    daily: list[Quest]
    weekly: list[Quest]
    resets: Resets


class Claim(BaseModel):
    quest: Quest
    granted: Reward
    level_before: int
    level_after: int
    unlocks: list[Unlock]


class VenueStamp(BaseModel):
    canteen_id: int
    name: str
    tier: Tier
    first_at: int | None


class DishStamp(BaseModel):
    dish_id: int
    name: str
    canteen_name: str
    tier: Tier
    first_at: int


class MilestoneReward(BaseModel):
    xp: int
    unlock_key: str | None


class Milestone(BaseModel):
    id: str
    label: str
    progress: int
    target: int
    reached: bool
    reward: MilestoneReward


class Stamps(BaseModel):
    venues: list[VenueStamp]
    dishes: list[DishStamp]
    milestones: list[Milestone]


class Rule(BaseModel):
    kind: Literal["default", "shop", "level", "milestone", "achievement", "streak", "season"]
    text: str
    progress: int
    target: int


class CollectionItem(BaseModel):
    key: str
    item: str
    color: str
    slot: str
    label: str
    rarity: Rarity
    unlocked: bool
    equipped: bool
    rule: Rule
    price_coins: int | None


class Collection(BaseModel):
    items: list[CollectionItem]


class Purchase(BaseModel):
    key: str
    coins_left: int


class Achievement(BaseModel):
    id: str
    label: str
    tier: Literal["bronze", "silver", "gold"] | None
    progress: int
    next_target: int | None


class LeaderboardItem(BaseModel):
    rank: int
    user_id: str
    display_name: str
    level: int
    frame: Rarity | None
    xp: int
    is_self: bool


class Leaderboard(BaseModel):
    items: list[LeaderboardItem]
    self_rank: int | None


class Visibility(StrictInput):
    show_level: StrictBool = True
    show_collection: StrictBool = True
    show_stamps: StrictBool = True
    show_badges: StrictBool = True
    show_streaks: StrictBool = False
    leaderboard_opt_in: StrictBool = False


class VisibilityInput(StrictInput):
    show_level: StrictBool | None = None
    show_collection: StrictBool | None = None
    show_stamps: StrictBool | None = None
    show_badges: StrictBool | None = None
    show_streaks: StrictBool | None = None
    leaderboard_opt_in: StrictBool | None = None


class PublicCollectionItem(BaseModel):
    key: str
    label: str
    rarity: Rarity


class PublicCollection(Count):
    items: list[PublicCollectionItem]


class PublicProgress(BaseModel):
    # Exclude unset fields on the route so visibility flags still omit whole fields.
    level: int | None = None
    frame: Rarity | None = None
    collection: PublicCollection | None = None
    stamps: dict | None = None
    badges: list[dict] | None = None
    streaks: list[dict] | None = None
