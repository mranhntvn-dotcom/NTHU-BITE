"""Hybrid recommender: item-item CF, cold-start prior, Thompson exploration, DPP diversity."""
from datetime import date, timedelta

from app.modules.club.models import MealLog
from app.modules.food.models import Canteen, Dish, DishNutrition
from app.modules.food.planner import Candidate, recommend
from app.modules.food.recsys import MIN_SUPPORT, build_signals, campus_signals
from app.modules.food.taste import build_profile, reasons

TODAY = date.today()


def test_item_item_similarity_needs_support_and_is_symmetric():
    rows = [("a", 1), ("a", 2), ("b", 1), ("b", 2), ("c", 1), ("c", 3)]
    signals = build_signals(rows)
    assert signals.neighbours[1][2] == signals.neighbours[2][1] > 0
    # Only one student ate 1 and 3 together: below MIN_SUPPORT, so it never leaks.
    assert 3 not in signals.neighbours.get(1, {})
    assert 3 not in signals.popularity  # one eater only
    assert signals.cf_score({1: 1.0}, 2) > signals.cf_score({1: 1.0}, 3) == 0.0
    assert signals.cf_score({}, 2) == 0.0


def test_thompson_draw_is_seeded_and_tracks_repeat_orders():
    rows = [(u, 7) for u in "abcd" for _ in range(2)] + [(u, 8) for u in "abcd"]
    signals = build_signals(rows)
    assert signals.repeats[7] == 4 and signals.repeats[8] == 0
    assert signals.satisfaction_sample(7, "u:day") == signals.satisfaction_sample(7, "u:day")
    loved = sum(signals.satisfaction_sample(7, f"s{i}") for i in range(200)) / 200
    once = sum(signals.satisfaction_sample(8, f"s{i}") for i in range(200)) / 200
    assert loved > 0.7 > 0.3 > once  # Beta(5,1) vs Beta(1,5) means
    assert build_signals([("a", 9)]).satisfaction_sample(9, "x") is None  # < MIN_SUPPORT
    assert MIN_SUPPORT >= 2


def _seed(db, me):
    db.add(Canteen(id=1, name="Hall", area="Campus", description="", source="test"))
    db.flush()
    for dish_id, name in [(1, "[Curry House] Pork Curry"), (2, "[Noodle Bar] Beef Noodles"),
                          (3, "[Wok Stall] Fried Rice")]:
        db.add(Dish(id=dish_id, canteen_id=1, name=name, description="Category: rice",
                    price_twd=80, diet="omnivore", tags=[], source="test"))
        db.add(DishNutrition(dish_id=dish_id, kcal=700, protein_g=30, carb_g=80, fat_g=20,
                             is_demo=True))
    db.flush()
    logs = [(me, 1)] + [(f"other-{i}", d) for i in range(3) for d in (1, 2)]
    for index, (user, dish_id) in enumerate(logs):
        db.add(MealLog(id=f"log-{index}", user_id=user, client_key=f"k{index}", dish_id=dish_id,
                       meal_date=(TODAY - timedelta(days=5)).isoformat(), snapshot={},
                       created_at=index))
    db.commit()


def test_collaborative_signal_lifts_what_similar_students_eat(session_factory, account):
    me = account["user"]["id"]
    with session_factory() as db:
        from app.modules.auth.models import User
        for i in range(3):
            db.add(User(id=f"other-{i}", username=f"other{i}", created_at=0,
                        password_hash="x", display_name=f"Other {i}"))
        db.flush()
        _seed(db, me)
        profile = build_profile(db, me, today=TODAY)
        dishes = {d.id: d for d in db.query(Dish).all()}
        # Noodle Bar shares no features with my Curry House history, but students who eat curry
        # also eat these noodles; the unrelated fried rice gets no such lift.
        assert profile.collaborative(2) > 0 == profile.collaborative(3)
        assert profile.affinity(dishes[2]) > profile.affinity(dishes[3])
        assert any("similar taste" in r for r in reasons([dishes[2]], profile))
        assert campus_signals(db, TODAY) is campus_signals(db, TODAY)  # cached until logs change


def _catalog():
    stalls = ["A", "A", "A", "B", "B", "C", "D"]
    return [Candidate(i, 50 + i, "omnivore", ("rice",), kcal=600, protein_g=25,
                      category="rice", vendor=stall, affinity=0.1 * (7 - i))
            for i, stall in enumerate(stalls, start=1)]


def test_dpp_keeps_the_best_plan_first_and_spreads_the_rest():
    plain = recommend(_catalog(), 200, meals=2)
    varied = recommend(_catalog(), 200, meals=2, diversity=True)
    assert varied[0].dish_ids == plain[0].dish_ids  # the mode's best plan stays option one
    assert len(varied) == 3 and len({p.dish_ids for p in varied}) == 3

    def overlap(plans):
        return sum(len(set(a.dish_ids) & set(b.dish_ids))
                   for i, a in enumerate(plans) for b in plans[i + 1:])
    assert overlap(varied) < overlap(plain)
    assert all(p.total_twd <= 200 for p in varied)


def test_dpp_is_deterministic_and_a_noop_on_tiny_pools():
    assert recommend(_catalog(), 200, meals=2, diversity=True) == \
        recommend(_catalog(), 200, meals=2, diversity=True)
    two = _catalog()[:2]
    assert recommend(two, 200, meals=1, diversity=True) == recommend(two, 200, meals=1)
