import copy
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from app.modules.food.import_catalog import import_catalog, validate_catalog
from migrations.bootstrap import bootstrap


def synthetic_catalog():
    return {
        "canteens": [
            {"id": 1, "name": "[DEMO] Test venue", "area": "Synthetic",
             "description": "", "source": "Automated test fixture", "is_demo": True}
        ],
        "dishes": [
            {"id": 1, "canteen_id": 1, "name": "[DEMO] Test dish", "description": "",
             "price_twd": 60, "diet": "vegan", "tags": ["rice"], "available": True,
             "source": "Automated test fixture", "is_demo": True}
        ],
    }


class CatalogImportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "bite.db"
        bootstrap(self.path)

    def test_atomic_import_persists_provenance_and_demo_labels(self):
        self.assertEqual(import_catalog(self.path, synthetic_catalog()), (1, 1))
        with closing(sqlite3.connect(self.path)) as db, db:
            self.assertEqual(
                db.execute("SELECT price_twd, is_demo, source FROM dishes").fetchone(),
                (60, 1, "Automated test fixture"),
            )

    def test_existing_records_never_overwritten_and_transaction_rolls_back(self):
        import_catalog(self.path, synthetic_catalog())
        data = synthetic_catalog()
        data["canteens"][0]["id"] = 2
        data["dishes"][0]["canteen_id"] = 2
        with self.assertRaises(sqlite3.IntegrityError):
            import_catalog(self.path, data)
        with closing(sqlite3.connect(self.path)) as db, db:
            self.assertEqual(db.execute("SELECT id FROM canteens").fetchall(), [(1,)])
            self.assertEqual(db.execute("SELECT canteen_id FROM dishes").fetchall(), [(1,)])

    def test_invalid_dataset_never_writes(self):
        cases = [
            ("price_twd", -1), ("price_twd", 55.5), ("diet", "unknown"),
            ("canteen_id", 99), ("tags", ["fabricated-calories"]),
            ("tags", ["rice", "rice"]), ("available", 1), ("is_demo", False),
            ("source", ""), ("name", "Unlabeled synthetic"),
        ]
        for key, value in cases:
            data = synthetic_catalog()
            data["dishes"][0][key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                import_catalog(self.path, data)
        with closing(sqlite3.connect(self.path)) as db, db:
            self.assertEqual(db.execute("SELECT count(*) FROM dishes").fetchone()[0], 0)

    def test_rejects_unrecognized_fields_including_nutrition(self):
        data = synthetic_catalog()
        data["dishes"][0]["calories"] = 200
        with self.assertRaises(ValueError):
            validate_catalog(data)

    def test_duplicate_ids_and_missing_parent_rejected(self):
        for collection in ("dishes", "canteens"):
            data = synthetic_catalog()
            data[collection].append(copy.deepcopy(data[collection][0]))
            with self.assertRaises(ValueError):
                validate_catalog(data)

    def test_missing_database_is_not_created(self):
        missing = self.path.parent / "missing.db"
        with self.assertRaisesRegex(ValueError, "does not exist"):
            import_catalog(missing, synthetic_catalog())
        self.assertFalse(missing.exists())

    def test_empty_supplied_template_has_no_fabricated_records(self):
        self.assertEqual(import_catalog(self.path, {"canteens": [], "dishes": []}), (0, 0))

    def test_wrong_schema_refused(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE alembic_version SET version_num='future'")
        with self.assertRaisesRegex(ValueError, "revision 0001"):
            import_catalog(self.path, synthetic_catalog())


class BootstrapTests(unittest.TestCase):
    def test_initialization_is_persistent_and_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bite.db"
            self.assertTrue(bootstrap(path))
            import_catalog(path, synthetic_catalog())
            self.assertFalse(bootstrap(path))
            with closing(sqlite3.connect(path)) as db, db:
                self.assertEqual(db.execute("SELECT count(*) FROM dishes").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT version_num FROM alembic_version").fetchone(),
                                 ("0001",))

    def test_failed_ddl_does_not_leave_partial_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "failed.db"
            with patch("migrations.bootstrap.UPGRADE", (
                "CREATE TABLE partial (value INTEGER)", "INVALID SQL",
            )):
                with self.assertRaises(sqlite3.OperationalError):
                    bootstrap(path)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(
                    db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall(),
                    [],
                )
            self.assertTrue(bootstrap(path))

    def test_unknown_existing_database_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.db"
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE existing (value INTEGER)")
                db.execute("INSERT INTO existing VALUES (42)")
            with self.assertRaisesRegex(ValueError, "Existing database"):
                bootstrap(path)
            with closing(sqlite3.connect(path)) as db, db:
                self.assertEqual(db.execute("SELECT value FROM existing").fetchone(), (42,))
                self.assertEqual(
                    db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall(),
                    [("existing",)],
                )


if __name__ == "__main__":
    unittest.main()
