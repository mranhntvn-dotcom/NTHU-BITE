import sqlite3
import unittest

from migrations.schema_v1 import DOWNGRADE, UPGRADE


class SQLiteSchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("PRAGMA foreign_keys=ON")
        for statement in UPGRADE:
            self.db.execute(statement)

    def user(self, identifier="u1", email="synthetic@example.com"):
        self.db.execute(
            "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)",
            (identifier, email, "Synthetic user", "test-hash", "", 123),
        )

    def canteen(self):
        self.db.execute(
            "INSERT INTO canteens VALUES (1, 'Test venue', 'Test', '', 'test fixture', 1)"
        )

    def dish(self, price=80, diet="vegan"):
        self.db.execute(
            "INSERT INTO dishes VALUES (1, 1, 'Test dish', '', ?, ?, '[]', 1, 'fixture', 1)",
            (price, diet),
        )

    def test_user_email_uniqueness(self):
        self.user()
        with self.assertRaises(sqlite3.IntegrityError):
            self.user("u2")

    def test_sessions_reject_nonexistent_users(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO auth_sessions VALUES ('hash', 'missing', 456)")

    def test_user_deletion_cascades_sessions(self):
        self.user()
        self.db.execute("INSERT INTO auth_sessions VALUES ('hash', 'u1', 456)")
        self.db.execute("DELETE FROM users WHERE id='u1'")
        self.assertEqual(self.db.execute("SELECT count(*) FROM auth_sessions").fetchone()[0], 0)

    def test_integer_positive_twd_prices(self):
        self.canteen()
        for invalid in (0, -1, 3001, 99.5):
            with self.subTest(price=invalid), self.assertRaises(sqlite3.IntegrityError):
                self.dish(invalid)
        self.dish(80)
        self.assertEqual(self.db.execute("SELECT price_twd FROM dishes").fetchone()[0], 80)

    def test_canteen_deletion_preserves_referenced_food(self):
        self.canteen()
        self.dish()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("DELETE FROM canteens WHERE id=1")

    def test_diet_and_demo_flag_constraints(self):
        self.canteen()
        with self.assertRaises(sqlite3.IntegrityError):
            self.dish(diet="fabricated")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE canteens SET is_demo=2")

    def test_database_rollback(self):
        self.canteen()
        self.db.commit()
        self.dish()
        self.db.rollback()
        self.assertEqual(self.db.execute("SELECT count(*) FROM dishes").fetchone()[0], 0)

    def test_downgrade_and_upgrade_on_disposable_database(self):
        self.canteen()
        self.dish()
        for statement in DOWNGRADE:
            self.db.execute(statement)
        self.assertEqual(
            self.db.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0],
            0,
        )
        for statement in UPGRADE:
            self.db.execute(statement)
        self.assertEqual(self.db.execute("SELECT count(*) FROM users").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
