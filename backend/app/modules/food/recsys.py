"""Campus-wide signals for the hybrid planner/Bibi recommender. Aggregates only, server-side.

Public techniques used (all well documented and used in production recommenders):
- Item-to-item collaborative filtering (Linden, Smith & York, "Amazon.com Recommendations:
  Item-to-Item Collaborative Filtering", IEEE Internet Computing 2003): cosine similarity between
  dishes from how many students ate both.
- Bayesian-smoothed popularity as the cold-start prior (few logs -> lean on what campus likes).
- Thompson sampling over a Beta "would eat it again" posterior (repeat orders / students who
  tried it), the bandit approach behind e.g. Netflix artwork personalisation. Seeded per
  user + day so a plan is stable within the day but explores across days.

Privacy: a similarity or satisfaction value needs at least MIN_SUPPORT distinct students, so no
single person's history can be read back from a recommendation.
"""
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, timedelta

from sqlalchemy import func, select

from app.modules.club.models import MealLog

WINDOW_DAYS = 90
MIN_SUPPORT = 2  # distinct students behind any co-occurrence or satisfaction signal
NEIGHBOURS = 20  # strongest item-item neighbours kept per dish
MAX_DISHES_PER_USER = 60  # bounds the O(n^2) pair count per student


@dataclass
class CampusSignals:
    neighbours: dict[int, dict[int, float]] = field(default_factory=dict)
    popularity: dict[int, float] = field(default_factory=dict)  # 0..1, log-scaled distinct eaters
    trials: Counter = field(default_factory=Counter)  # students who ate the dish
    repeats: Counter = field(default_factory=Counter)  # students who ate it at least twice

    def cf_score(self, history: dict[int, float], dish_id: int) -> float:
        """Weighted mean similarity of a dish to the student's own history, 0..1."""
        total = sum(history.values())
        if not total:
            return 0.0
        return sum(w * self.neighbours.get(seen, {}).get(dish_id, 0.0)
                   for seen, w in history.items()) / total

    def satisfaction_sample(self, dish_id: int, seed: str) -> float | None:
        """Thompson draw from Beta(1 + repeaters, 1 + one-timers); None without enough support."""
        tried = self.trials[dish_id]
        if tried < MIN_SUPPORT:
            return None
        again = self.repeats[dish_id]
        rng = random.Random(hashlib.sha256(f"{seed}:{dish_id}".encode()).digest())
        return rng.betavariate(1 + again, 1 + tried - again)


def build_signals(rows: list[tuple[str, int]]) -> CampusSignals:
    """rows: (user_id, dish_id) per meal log. Pure, so it is unit-testable without a database."""
    per_user: dict[str, Counter] = defaultdict(Counter)
    for user_id, dish_id in rows:
        per_user[user_id][dish_id] += 1
    signals = CampusSignals()
    eaters: Counter = Counter()
    pairs: Counter = Counter()
    for counts in per_user.values():
        dishes = [d for d, _ in counts.most_common(MAX_DISHES_PER_USER)]
        for dish_id in dishes:
            eaters[dish_id] += 1
            signals.trials[dish_id] += 1
            if counts[dish_id] >= 2:
                signals.repeats[dish_id] += 1
        for i, a in enumerate(dishes):
            for b in dishes[i + 1:]:
                pairs[(a, b) if a < b else (b, a)] += 1
    neighbours: dict[int, dict[int, float]] = defaultdict(dict)
    for (a, b), together in pairs.items():
        if together < MIN_SUPPORT:
            continue
        similarity = together / math.sqrt(eaters[a] * eaters[b])
        neighbours[a][b] = neighbours[b][a] = similarity
    signals.neighbours = {d: dict(sorted(n.items(), key=lambda kv: -kv[1])[:NEIGHBOURS])
                          for d, n in neighbours.items()}
    top = max(eaters.values(), default=0)
    signals.popularity = {d: math.log1p(n) / math.log1p(top)
                          for d, n in eaters.items() if n >= MIN_SUPPORT and top}
    return signals


_cache: dict[int, tuple[tuple, CampusSignals]] = {}


def campus_signals(db, today: date | None = None) -> CampusSignals:
    """Signals for the last WINDOW_DAYS, rebuilt only when the meal logs change."""
    since = ((today or date.today()) - timedelta(days=WINDOW_DAYS)).isoformat()
    live = (MealLog.deleted.is_(False), MealLog.meal_date >= since)
    fingerprint = (since, *db.execute(
        select(func.count(), func.max(MealLog.created_at)).where(*live)).one())
    key = id(db.get_bind())
    cached = _cache.get(key)
    if cached and cached[0] == fingerprint:
        return cached[1]
    rows = db.execute(select(MealLog.user_id, MealLog.dish_id).where(*live)).all()
    signals = build_signals([(u, d) for u, d in rows])
    _cache[key] = (fingerprint, signals)
    return signals
