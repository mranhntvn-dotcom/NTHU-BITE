import sqlite3
import unittest
from contextlib import closing
from pathlib import Path

import pytest

from app.modules.food.import_catalog import import_catalog
from app.modules.food.import_menu import import_nutrition, menu_catalog, nutrition_rows, venue


def row(id_, price="80", **extra):
    base = {"id": str(id_), "store_name": "友記快餐館", "store_name_english": "You Ji Fast Food",
            "dish_name": "滷肉飯 Braised Pork Rice", "price": price, "calories": "", "protein": "",
            "carbs": "", "fat": "", "is_vegetarian": "FALSE", "is_official": "FALSE",
            "cuisine": "Taiwanese", "category": "rice", "EnglishName": "Braised Pork Rice",
            "ChineseName": "滷肉飯"}
    return base | extra


class MenuImportTests(unittest.TestCase):
    @pytest.fixture(autouse=True)
    def migrated(self, db_engine):
        self.path = Path(db_engine.url.database)

    def test_catalog_skips_unpriced_rows_and_reuses_an_identical_venue(self):
        catalog, skipped = menu_catalog(
            [row(1), row(2, price=""), row(3, is_vegetarian="TRUE", category="drinks")],
            venue(1003), 3000, "Test survey")
        self.assertEqual([d["id"] for d in catalog["dishes"]], [3001, 3003])
        self.assertEqual(catalog["dishes"][0]["name"], "[You Ji Fast Food] Braised Pork Rice")
        self.assertEqual(catalog["dishes"][0]["tags"], ["rice"])
        self.assertEqual(catalog["dishes"][1]["diet"], "vegetarian")
        self.assertEqual([r["id"] for r in skipped], ["2"])
        import_catalog(self.path, catalog)
        second, _ = menu_catalog([row(9)], venue(1003), 3000, "Test survey")
        import_catalog(self.path, second)  # same venue again must not collide
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM canteens").fetchone(), (1,))
            self.assertEqual(db.execute("SELECT count(*) FROM dishes").fetchone(), (3,))

    def test_changed_venue_fields_still_refuse(self):
        catalog, _ = menu_catalog([row(1)], venue(1003), 0, "Test survey")
        import_catalog(self.path, catalog)
        catalog["canteens"][0] = catalog["canteens"][0] | {"area": "Elsewhere"}
        catalog["dishes"][0]["id"] = 2
        with self.assertRaises(sqlite3.IntegrityError):
            import_catalog(self.path, catalog)

    def test_nutrition_upserts_official_and_estimate_flags_atomically(self):
        catalog, _ = menu_catalog([row(1), row(2)], venue(1003), 3000, "Test survey")
        import_catalog(self.path, catalog)
        rows = nutrition_rows([
            {"id": "1", "kcal": "565.4", "protein_g": "20", "carb_g": "80", "fat_g": "18",
             "basis": "official"},
            {"id": "2", "calories": "600", "protein": "25", "carbs": "85", "fat": "17",
             "is_official": "FALSE"},
            {"id": "3", "kcal": ""},
        ], "id", 3000)
        self.assertEqual(import_nutrition(self.path, rows), 2)
        import_nutrition(self.path, rows)  # re-import updates instead of failing
        with closing(sqlite3.connect(self.path)) as db:
            saved = db.execute("SELECT dish_id, kcal, is_demo FROM dish_nutritions ORDER BY 1")
            self.assertEqual(saved.fetchall(), [(3001, 565, 0), (3002, 600, 1)])
        with self.assertRaises(ValueError):
            import_nutrition(self.path, nutrition_rows([{"id": "99", "kcal": "500"}], "id", 3000))
        with self.assertRaises(ValueError):
            nutrition_rows([{"id": "1", "kcal": "9000"}], "id", 0)
