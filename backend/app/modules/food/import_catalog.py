"""Validate and atomically insert a supplied food catalog; no built-in food seed."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from app.modules.food.planner import DISH_DIETS, PREFERENCE_TAGS

CANTEEN_FIELDS = {"id", "name", "area", "description", "source", "is_demo"}
DISH_FIELDS = {
    "id", "canteen_id", "name", "description", "price_twd", "diet", "tags",
    "available", "source", "is_demo",
}


def bounded_string(value, name, maximum, *, allow_empty=False):
    if not isinstance(value, str) or len(value) > maximum:
        raise ValueError(f"{name} must be a string of at most {maximum} characters")
    if not allow_empty and not value.strip():
        raise ValueError(f"{name} is required")
    return value.strip()


def positive_id(value, name):
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive integer")


def validate_catalog(data):
    if not isinstance(data, dict) or set(data) != {"canteens", "dishes"}:
        raise ValueError("Catalog must contain only canteens and dishes lists")
    canteens = data["canteens"]
    dishes = data["dishes"]
    if not isinstance(canteens, list) or not isinstance(dishes, list):
        raise ValueError("canteens and dishes must be lists")
    if len(canteens) > 100 or len(dishes) > 1000:
        raise ValueError("Local import limit: 100 canteens and 1000 dishes")
    canteen_ids = {}
    for row in canteens:
        if not isinstance(row, dict) or set(row) != CANTEEN_FIELDS:
            raise ValueError("Canteen fields do not match the contract")
        positive_id(row["id"], "Canteen ID")
        if row["id"] in canteen_ids:
            raise ValueError("Duplicate canteen ID")
        canteen_ids[row["id"]] = row
        bounded_string(row["name"], "Canteen name", 100)
        bounded_string(row["area"], "Area", 100)
        bounded_string(row["description"], "Description", 300, allow_empty=True)
        bounded_string(row["source"], "Source", 300)
        if type(row["is_demo"]) is not bool:
            raise ValueError("is_demo must be a boolean")
        if row["is_demo"] and not row["name"].startswith("[DEMO] "):
            raise ValueError("Demo canteen names must start with [DEMO] ")
    dish_ids = set()
    for row in dishes:
        if not isinstance(row, dict) or set(row) != DISH_FIELDS:
            raise ValueError("Dish fields do not match the contract")
        positive_id(row["id"], "Dish ID")
        positive_id(row["canteen_id"], "Canteen ID")
        if row["id"] in dish_ids:
            raise ValueError("Duplicate dish ID")
        dish_ids.add(row["id"])
        if row["canteen_id"] not in canteen_ids:
            raise ValueError("Dish must reference a canteen in this catalog")
        bounded_string(row["name"], "Dish name", 100)
        bounded_string(row["description"], "Description", 300, allow_empty=True)
        bounded_string(row["source"], "Source", 300)
        if type(row["price_twd"]) is not int or not 1 <= row["price_twd"] <= 3000:
            raise ValueError("Price must be a whole TWD amount from 1 to 3000")
        if not isinstance(row["diet"], str) or row["diet"] not in DISH_DIETS:
            raise ValueError("Unsupported diet")
        if (
            not isinstance(row["tags"], list)
            or len(row["tags"]) > 5
            or not all(isinstance(tag, str) and tag in PREFERENCE_TAGS for tag in row["tags"])
            or len(set(row["tags"])) != len(row["tags"])
        ):
            raise ValueError("Tags must be distinct supported preference tags (maximum 5)")
        if type(row["is_demo"]) is not bool or type(row["available"]) is not bool:
            raise ValueError("is_demo and available must be booleans")
        if canteen_ids[row["canteen_id"]]["is_demo"] and not row["is_demo"]:
            raise ValueError("Dishes in a demo canteen must also be labeled demo")
        if row["is_demo"] and not row["name"].startswith("[DEMO] "):
            raise ValueError("Demo dish names must start with [DEMO] ")
    return canteens, dishes


def import_catalog(path: Path, data):
    canteens, dishes = validate_catalog(data)
    path = Path(path)
    if not path.is_file():
        raise ValueError("Database does not exist; run the explicit migration first")
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        try:
            version = db.execute("SELECT version_num FROM alembic_version").fetchall()
        except sqlite3.OperationalError as error:
            raise ValueError("Database is not migrated") from error
        if version not in (
            [("0001",)], [("0002",)], [("0003",)], [("0004",)],
            [("0005",)], [("0006",)], [("0007",)], [("0008",)], [("0009",)], [("0010",)],
            [("0011",)], [("0012",)], [("0013",)], [("0014",)], [("0015",)], [("0016",)],
            [("0017",)], [("0018",)], [("0019",)],
        ):
            raise ValueError("This importer requires a known schema revision 0001..0019")
        for row in canteens:
            # A venue already configured with identical fields may be shared by several catalogs.
            existing = db.execute(
                "SELECT name, area, description, source, is_demo FROM canteens WHERE id = ?",
                (row["id"],),
            ).fetchone()
            if existing == (row["name"].strip(), row["area"].strip(), row["description"].strip(),
                            row["source"].strip(), int(row["is_demo"])):
                continue
            db.execute(
                "INSERT INTO canteens (id, name, area, description, source, is_demo) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (row["id"], row["name"].strip(), row["area"].strip(),
                 row["description"].strip(), row["source"].strip(), row["is_demo"]),
            )
        for row in dishes:
            db.execute(
                "INSERT INTO dishes "
                "(id, canteen_id, name, description, price_twd, diet, tags, "
                "available, source, is_demo) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (row["id"], row["canteen_id"], row["name"].strip(), row["description"].strip(),
                 row["price_twd"], row["diet"], json.dumps(row["tags"]),
                 row["available"], row["source"].strip(), row["is_demo"]),
            )
    return len(canteens), len(dishes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("--database", type=Path, default=Path("data/bite.db"))
    args = parser.parse_args()
    try:
        if args.catalog.stat().st_size > 2_000_000:
            raise ValueError("Catalog must be at most 2 MB")
        data = json.loads(args.catalog.read_text(encoding="utf-8-sig"))
        counts = import_catalog(args.database, data)
    except (OSError, ValueError, TypeError, sqlite3.Error) as error:
        parser.exit(1, f"Catalog import refused: {error}\n")
    print(f"Inserted {counts[0]} canteens and {counts[1]} dishes. Existing data preserved.")


if __name__ == "__main__":
    main()
