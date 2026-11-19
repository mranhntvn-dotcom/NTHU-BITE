"""Turn a surveyed menu CSV (Fengyun.csv column layout) into a catalog, and import nutrition CSVs.

  python -m app.modules.food.import_menu catalog ../data-intake/fengyun/Fengyun.csv --canteen-id 1003 \
      --id-offset 3000 --source "NTHU Fengyun menu survey 2026-11" \
      --out data/fengyun_food_catalog.json
  python -m app.modules.food.import_menu nutrition ../data-intake/nutrition/fengyun.csv \
      --id-column id --id-offset 3000 --database data/bite.db
"""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from app.modules.food.import_catalog import validate_catalog

VENUES = Path(__file__).resolve().parents[4] / "docs/data/nthu-venues.json"
CATEGORY_TAGS = {"rice": ["rice"], "noodle": ["noodles"], "noodles": ["noodles"],
                 "pasta": ["noodles"], "soup": ["soup"], "congee": ["soup"], "salad": ["light"]}
NUTRITION_ALIASES = {"kcal": ("kcal", "calories"), "protein_g": ("protein_g", "protein"),
                     "carb_g": ("carb_g", "carbs"), "fat_g": ("fat_g", "fat")}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def venue(canteen_id):
    for row in json.loads(VENUES.read_text(encoding="utf-8"))["canteens"]:
        if row["id"] == canteen_id:
            return row
    raise ValueError(f"Canteen {canteen_id} is not in {VENUES.name}")


def menu_catalog(rows, canteen, id_offset, source):
    """Rows without a price are skipped (the database requires one) and returned for review."""
    dishes, skipped = [], []
    for row in rows:
        price = row["price"].strip()
        if not price:
            skipped.append(row)
            continue
        english = (row["EnglishName"] or row["dish_name"]).strip()
        details = [f"Vendor: {row['store_name_english']} {row['store_name']}".strip(),
                   row["ChineseName"].strip(), f"Cuisine: {row['cuisine']}",
                   f"Category: {row['category']}"]
        dishes.append({
            "id": id_offset + int(row["id"]),
            "canteen_id": canteen["id"],
            "name": f"[{row['store_name_english'].strip()}] {english}"[:100],
            "description": " | ".join(part for part in details if part)[:300],
            "price_twd": round(float(price)),
            "diet": "vegetarian" if row["is_vegetarian"].strip().upper() == "TRUE" else "omnivore",
            "tags": CATEGORY_TAGS.get(row["category"].strip().lower(), []),
            "available": True,
            "source": source,
            "is_demo": False,
        })
    catalog = {"canteens": [canteen], "dishes": dishes}
    validate_catalog(catalog)
    return catalog, skipped


def nutrition_rows(rows, id_column, id_offset):
    """Rows missing kcal are skipped. Only rows marked official count as non-estimates."""
    result = []
    for row in rows:
        values = {}
        for field, names in NUTRITION_ALIASES.items():
            raw = next((row[name].strip() for name in names if row.get(name, "").strip()), "")
            values[field] = float(raw) if raw else None
        if values["kcal"] is None:
            continue
        official = (row.get("basis", "").strip() == "official"
                    or row.get("is_official", "").strip().upper() == "TRUE")
        kcal = round(values["kcal"])
        if not 1 <= kcal <= 5000 or any(values[k] is not None and values[k] < 0 for k in values):
            raise ValueError(f"Nutrition out of range for row {row[id_column]}")
        result.append((id_offset + int(row[id_column]), kcal, values["protein_g"] or 0.0,
                       values["carb_g"] or 0.0, values["fat_g"] or 0.0, not official))
    return result


def import_nutrition(path, rows):
    """Upsert into dish_nutritions in one transaction; every dish must already exist."""
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        missing = [r[0] for r in rows
                   if db.execute("SELECT 1 FROM dishes WHERE id=?", (r[0],)).fetchone() is None]
        if missing:
            raise ValueError(f"{len(missing)} dishes are not in the database, e.g. {missing[:5]}")
        db.executemany(
            "INSERT INTO dish_nutritions (dish_id, kcal, protein_g, carb_g, fat_g, is_demo) "
            "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(dish_id) DO UPDATE SET kcal=excluded.kcal, "
            "protein_g=excluded.protein_g, carb_g=excluded.carb_g, fat_g=excluded.fat_g, "
            "is_demo=excluded.is_demo",
            rows,
        )
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cat = sub.add_parser("catalog")
    cat.add_argument("csv", type=Path)
    cat.add_argument("--canteen-id", type=int, required=True)
    cat.add_argument("--id-offset", type=int, required=True)
    cat.add_argument("--source", required=True)
    cat.add_argument("--out", type=Path, required=True)
    nut = sub.add_parser("nutrition")
    nut.add_argument("csv", type=Path)
    nut.add_argument("--id-column", default="dish_id")
    nut.add_argument("--id-offset", type=int, default=0)
    nut.add_argument("--database", type=Path, default=Path("data/bite.db"))
    args = parser.parse_args()
    try:
        rows = read_csv(args.csv)
        if args.command == "catalog":
            catalog, skipped = menu_catalog(
                rows, venue(args.canteen_id), args.id_offset, args.source)
            args.out.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
            print(f"Wrote {len(catalog['dishes'])} dishes; skipped {len(skipped)} without a price"
                  + "".join(f"\n  - {r['id']} {r['dish_name']}" for r in skipped))
        else:
            parsed = nutrition_rows(rows, args.id_column, args.id_offset)
            count = import_nutrition(args.database, parsed)
            print(f"Imported nutrition for {count} dishes.")
    except (OSError, ValueError, KeyError, sqlite3.Error) as error:
        parser.exit(1, f"Menu import refused: {error}\n")


if __name__ == "__main__":
    main()
