# Food data provenance and import

No NTHU venue/menu dataset was supplied. Production database starts empty.
There is no automatic seed and no food record is presented as verified campus data.
Synthetic fixtures are used only in tests and explicitly labeled [DEMO].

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
must also be demo records. Demo approval remains pending; no demo seed was created.

From backend, after explicit migration:
python -m app.modules.food.import_catalog path/to/your-catalog.json --database data/bite.db

Imports insert only. Existing ID collisions abort and roll back the entire
transaction; nothing is overwritten. There is no unauthenticated catalog write API.
Menu/price update policy is OPEN and is not silently implemented.

## Offline database initialization

python -m migrations.bootstrap --database data/bite.db

This explicit command applies the same v0001 DDL used by Alembic, records
revision 0001, and only initializes an empty database. It preserves a known
existing v0001 database and refuses unknown existing schemas. Future schema
revisions use Alembic; never downgrade a user's database to resolve a mismatch.
