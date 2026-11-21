"""Version-one economy and reward definitions. No economy values live in routers."""

from dataclasses import dataclass
from math import isqrt

MAX_LEVEL = 50
LEVEL_FACTOR = 25
LEVEL_COINS = 20
DAILY_REWARDS = (10, 15, 20, 25, 30, 40, 60)  # coins by streak day 1-7
SHOP_SIZE = 4
DAILY_MEAL_CAP = 3
DAILY_POST_CAP = 2
QUEST_COUNT = 3
MUTATION_LIMIT = 30
XP = {"meal": 10, "photo": 15, "together": 40, "dish": 25, "venue": 40, "gold": 25}
QUEST_REWARDS = {"daily": {"xp": 30, "coins": 10}, "weekly": {"xp": 120, "coins": 50}}
POST_XP = 5
STREAK_REWARDS = {3: 50, 7: 100, 14: 200, 30: 500}
SEASON_TIERS = (500, 1500, 3000)
SEASON_UNLOCKS = {
    "hoodie:seasonal_2026_11": "2026-11",
    "hoodie:seasonal_2026_12": "2026-12",
}
RARITIES = ("Common", "Rare", "Epic", "Legendary", "Seasonal")
ACHIEVEMENT_XP = (25, 75, 150)
TIERS = ("bronze", "silver", "gold")
VISIBILITY_DEFAULTS = {
    "show_level": True,
    "show_collection": True,
    "show_stamps": True,
    "show_badges": True,
    "show_streaks": False,
    "leaderboard_opt_in": False,
}


def xp_to_level(level: int) -> int:
    return LEVEL_FACTOR * level * (level - 1)


def level_for_xp(xp: int) -> int:
    return min(MAX_LEVEL, (1 + isqrt(1 + 4 * max(0, xp) // LEVEL_FACTOR)) // 2)


@dataclass(frozen=True)
class QuestDefinition:
    key: str
    title: str
    description: str
    metric: str
    target: int = 1


DAILY_QUESTS = (
    QuestDefinition("lunch", "Lunch chapter", "Log a meal between 11:00 and 14:00.", "lunch"),
    QuestDefinition("new_dish", "Try something new", "Collect a new dish stamp.", "new_dish"),
    QuestDefinition(
        "different_venue",
        "Change of scene",
        "Eat at a different canteen than yesterday.",
        "different_venue",
    ),
    QuestDefinition("story", "Share a food story", "Create a food post.", "posts"),
    QuestDefinition("plan", "Plan tomorrow", "Save tomorrow's meal plan.", "plans"),
    QuestDefinition("photo", "Picture your meal", "Add a same-day meal photo.", "photos"),
)
WEEKLY_QUESTS = (
    QuestDefinition("table", "Pull up a chair", "Confirm attendance at a Together meal.", "tables"),
    QuestDefinition("stamps", "Passport pages", "Collect three new food stamps.", "new_stamps", 3),
    QuestDefinition("gold", "Golden moments", "Earn two gold stamps.", "new_gold", 2),
    QuestDefinition("days", "Five chapters", "Log meals on five different days.", "meal_days", 5),
    QuestDefinition("pair", "Keep in touch", "Keep a pair streak for five days.", "pair_days", 5),
)
QUEST_POOLS = {"daily": DAILY_QUESTS, "weekly": WEEKLY_QUESTS}
# Targets for "all venues" are derived from the current Food catalog, never hardcoded.
MILESTONES = (
    ("dish_5", "Five dish stamps", "dishes", 5, 50, None),
    ("dish_15", "Fifteen dish stamps", "dishes", 15, 100, None),
    ("dish_30", "Thirty dish stamps", "dishes", 30, 200, None),
    ("dish_60", "Sixty dish stamps", "dishes", 60, 500, None),
    ("venue_3", "Three venue stamps", "venues", 3, 75, None),
    ("venue_all", "Every campus venue", "venues", "all", 200, None),
    ("gold_5", "Five gold stamps", "gold", 5, 100, "hoodie:night_market_neon"),
    ("gold_15", "Fifteen gold stamps", "gold", 15, 300, "tee:shuimu_stamp"),
    ("gold_30", "Thirty gold stamps", "gold", 30, 600, "blazer:golden"),
)
ACHIEVEMENTS = (
    ("explorer", "Explorer", "dishes", (5, 15, 30)),
    ("regular", "Regular", "meal_days", (1, 7, 30)),
    ("host", "Table host", "hosted", (1, 5, 15)),
    ("storyteller", "Storyteller", "posts", (2, 10, 30)),
    ("night_owl", "Night owl", "night", (3, 7, 15)),
)
# key -> rarity, rule kind, text, metric, target, price. Keys are item:color.
UNLOCKS = {
    "stripe_knit:tomato": ("Rare", "shop", "Buy for 100 Bite Coins.", "coins", 100, 100),
    "tee:mint": ("Common", "shop", "Buy for 60 Bite Coins.", "coins", 60, 60),
    "shirt:butter": ("Common", "shop", "Buy for 60 Bite Coins.", "coins", 60, 60),
    "cardigan:mocha": ("Common", "shop", "Buy for 60 Bite Coins.", "coins", 60, 60),
    "hoodie:ocean": ("Rare", "shop", "Buy for 120 Bite Coins.", "coins", 120, 120),
    "blazer:burgundy": ("Rare", "shop", "Buy for 120 Bite Coins.", "coins", 120, 120),
    "sneakers:sunset": ("Rare", "shop", "Buy for 120 Bite Coins.", "coins", 120, 120),
    "varsity:aurora": ("Epic", "shop", "Buy for 240 Bite Coins.", "coins", 240, 240),
    "blazer:midnight_rose": ("Epic", "shop", "Buy for 240 Bite Coins.", "coins", 240, 240),
    "varsity:cyan": ("Rare", "level", "Reach level 3.", "level", 3, None),
    "varsity:tomato": ("Rare", "level", "Reach level 6.", "level", 6, None),
    "stripe_knit:forest": ("Rare", "level", "Reach level 9.", "level", 9, None),
    "hoodie:night_market_neon": ("Epic", "milestone", "Collect 5 gold stamps.", "gold", 5, None),
    "tee:shuimu_stamp": ("Epic", "milestone", "Collect 15 gold stamps.", "gold", 15, None),
    "hoodie:pair_neon": (
        "Epic",
        "streak",
        "Keep a verified pair streak for 14 days.",
        "pair_days",
        14,
        None,
    ),
    "blazer:golden": ("Legendary", "milestone", "Collect 30 gold stamps.", "gold", 30, None),
    "tie:golden": (
        "Legendary",
        "milestone",
        "Collect gold stamps at every current venue.",
        "gold_venues",
        "all",
        None,
    ),
    "hoodie:golden": (
        "Legendary",
        "streak",
        "Keep a verified pair streak for 30 days.",
        "pair_days",
        30,
        None,
    ),
    "hoodie:seasonal_2026_11": (
        "Seasonal",
        "season",
        "Reach season tier 2 in November 2026.",
        "season_xp",
        SEASON_TIERS[1],
        None,
    ),
    "hoodie:seasonal_2026_12": (
        "Seasonal",
        "season",
        "Reach season tier 2 in December 2026.",
        "season_xp",
        SEASON_TIERS[1],
        None,
    ),
}
