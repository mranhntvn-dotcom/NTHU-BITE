# Food data provenance and import

## Planned nutrition and imagery requirements — 2026-10-11

The [UI refresh](features/UI-REFRESH.md) adds daily planned nutrition and photo-led
food discovery. Future reviewed catalog data must include approved image rights/
provenance and nutrition serving basis, source, verification date and data status.
Missing nutrition is unknown; partial totals need coverage labels; synthetic
nutrition/imagery must never be presented as verified NTHU facts. No external
nutrition service or dataset has been selected by this task.

The current importer schema below is unchanged and rejects extra nutrition/image
fields. Extend validation, API/schema and preservation tests through a reviewed
implementation task before importing those fields. Do not change existing fixtures
or saved records to make the new requirement appear complete.

No verified NTHU venue/menu dataset was supplied. New databases start empty;
there is no automatic seed. The project-leader approvals in root DECISIONS.md
authorize an explicit synthetic demo import. docs/data/demo-catalog.json contains
two invented venues and eight dishes, all [DEMO]-prefixed, is_demo=true and carrying
synthetic provenance. These records were explicitly imported into the saved local
database during MVP-COMPLETION, after backing up and preserving original rows.
No record is presented as an actual campus venue/menu or nutrition fact.

Fill a copy of docs/data/food-catalog.template.json with human-verified records.
Every record requires source text (reference and verification date recommended).
The importer validates structure; it cannot certify factual accuracy.
Prices are whole TWD and diets are catalog labels, not allergy guarantees.
Do not import calorie, nutrition, location or personal information fields.

Canteen fields: id, name, area, description, source, is_demo.
Dish fields: id, canteen_id, name, description, price_twd, diet, tags,
available, source, is_demo. All fields required. IDs are positive integers.
Diets: omnivore/vegetarian/vegan. Tags: rice/noodles/soup/light/comfort.
If is_demo=true, names must start with [DEMO] and children of a demo canteen
must also be demo records. Demo import is approved; it stays explicit and insert-only.

From backend, after explicit migration:
python -m app.modules.food.import_catalog path/to/your-catalog.json --database data/bite.db

Imports insert only. Existing ID collisions abort and roll back the entire
transaction; nothing is overwritten. There is no unauthenticated catalog write API.
Menu/price update policy is OPEN and is not silently implemented.
A canteen row identical to one already in the database (same ID and fields, e.g. a venue
from docs/data/nthu-venues.json) is reused, so several catalogs can share one venue.

Surveyed menu CSVs (the Fengyun.csv column layout) and nutrition CSVs:
python -m app.modules.food.import_menu catalog ../data-intake/fengyun/Fengyun.csv --canteen-id 1003 --id-offset 3000 --source "..." --out data/fengyun_food_catalog.json
python -m app.modules.food.import_menu nutrition ../data-intake/nutrition/fengyun.csv --id-column id --id-offset 3000

Stall floors and opening hours live next to each shop in docs/data/nthu-venues.json and are
read at request time by app/modules/food/hours.py (no database column):
"floor": "2F", "hours": {"mon": "11:00-14:00,17:00-20:00", ..., "sun": "closed"},
"closed_dates": [{"date": "2026-11-13", "part": "dinner"}], "hours_note": "...".
Times are Taiwan time; a missing weekday means unknown. GET /food/shops adds floor, today_hours,
open_now and hours_note. Source: NTHU General Affairs vendor list (hours_source in the file).
Re-run `python -m app.modules.food.venues ../docs/data/nthu-venues.json` after editing names.

Dish ID ranges: Xiao Chi Bu 1-999, Shuimu 2001-2999, Fengyun 3001-3999 (offset + CSV id).
Rows without a price are skipped and listed. Nutrition is upserted into dish_nutritions;
rows not marked official (basis=official or is_official=TRUE) are stored as estimates.

## Offline database initialization

python -m migrations.bootstrap --database data/bite.db

This explicit command applies the same v0001 DDL used by Alembic, records
revision 0001, and only initializes an empty database. It preserves a known
existing v0001 database and refuses unknown existing schemas. Current API requires 0005: apply Alembic upgrade head after bootstrap; never downgrade a user's database to resolve a mismatch.
