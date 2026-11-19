import pytest

from app.modules.food.models import Canteen, Dish
from app.modules.food.repository import list_dishes


@pytest.fixture
def sample_catalog(session_factory):
    with session_factory() as db:
        db.add_all([
            Canteen(
                id=1, name="Xiao Chi Bu", area="Main Campus",
                source="test fixture", is_demo=True,
            ),
            Canteen(
                id=2, name="Shui Mu", area="North Campus",
                source="test fixture", is_demo=True,
            ),
        ])
        db.flush()
        db.add_all([
            Dish(
                id=1, canteen_id=1, name="[Haofu Curry] Fried Chicken",
                price_twd=90, diet="omnivore", tags=["rice"],
                source="test fixture", is_demo=True,
            ),
            Dish(
                id=2, canteen_id=1, name="[Su Beef Noodles] Braised Beef Noodles",
                price_twd=120, diet="omnivore", tags=["noodles", "soup"],
                source="test fixture", is_demo=True,
            ),
            Dish(
                id=3, canteen_id=2, name="[Bao So Hard] Fresh Veggie Bun",
                price_twd=30, diet="vegetarian", tags=["comfort"],
                source="test fixture", is_demo=True,
            ),
        ])
        db.commit()


def test_smart_search_acronym_expansion(session_factory, sample_catalog):
    with session_factory() as db:
        # XCB expands to Xiao Chi Bu (canteen id 1 has dishes 1 and 2)
        items, total = list_dishes(db, q="XCB")
        assert total == 2
        assert {d.id for d in items} == {1, 2}

        # Lowercase xcb also works
        items, total = list_dishes(db, q="xcb")
        assert total == 2

        # SBN expands to Su Beef Noodles
        items, total = list_dishes(db, q="sbn")
        assert total == 1
        assert items[0].id == 2


def test_smart_search_typo_correction(session_factory, sample_catalog):
    with session_factory() as db:
        # 'chikcen' typo corrects to 'chicken'
        items, total = list_dishes(db, q="chikcen")
        assert total == 1
        assert items[0].id == 1

        # 'nodle' typo corrects to 'noodles'
        items, total = list_dishes(db, q="nodle")
        assert total == 1
        assert items[0].id == 2


def test_smart_search_compound_acronym_and_keyword(session_factory, sample_catalog):
    with session_factory() as db:
        # 'xcb chicken' matches dishes in Xiao Chi Bu with chicken
        items, total = list_dishes(db, q="xcb chicken")
        assert total == 1
        assert items[0].id == 1


def test_smart_search_safe_on_wildcards_and_unknown(session_factory, sample_catalog):
    with session_factory() as db:
        for q in ("%", "_", "???", "unobtainablexyz"):
            items, total = list_dishes(db, q=q)
            assert total == 0
            assert items == []
