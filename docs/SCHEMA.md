# LOCAL-MVP schema v1

Authoritative SQLite DDL: backend/migrations/schema_v1.py.
Alembic revision: 0001. Apply explicitly with python -m alembic upgrade head.
The API rejects a database without this revision; it does not create tables.

| Table | Ownership | Main fields | Deletion/constraints |
| --- | --- | --- | --- |
| users | Auth | UUID id, normalized unique email, name, Argon2id hash, bio, UTC created_at | Name/bio bounds; no password API output |
| auth_sessions | Auth | SHA-256 token hash, user FK, UTC expires_at | User delete cascades; logout deletes one session |
| canteens | Food | integer id, name, area, description, source, is_demo | Provenance required; referenced canteens cannot be deleted |
| dishes | Food | integer id, canteen FK, name, integer price_twd, diet, tags JSON, available, source, is_demo | TWD 1..3000, supported diets, real FK, provenance |

SQLite foreign_keys is enabled on every SQLAlchemy connection. Tests run DDL
against disposable SQLite databases; production downgrade would delete data and
is not part of run commands. No media/social/together tables are invented.
Prices are whole TWD units for this slice; supporting fractional currency
would be a future shared-contract change. No nutrition or GPS data is stored.

Review: new schema authorized as part of the user's initialization task.
Different-member review remains required before a future merge.
