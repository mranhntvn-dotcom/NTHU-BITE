# LOCAL-MVP schema revision 0007

## Social/Together V2 and activity — 2026-10-15

Additive migration0007 over0006 adds `canteen_locations`, `food_shops`,
`post_likes`, `post_comments`, `poll_options`, `poll_votes`,
`together_venue_changes`, `together_meal_photos`, `together_meal_shops`,
`capture_tickets`, and `notifications`. Posts add purpose (legacy by default)
and shop reference. Together sessions add policy_version (1 for history),
confirmation_mode (gps/test), canteen/snapshotted building coordinates/radius,
venue_version/locked and gps_verified_at (both-confirmation time in test mode).
No user GPS coordinates are persisted. All original columns and values remain.

Photo ownership is unique per session/user. Votes/likes are unique per post/user;
shops per session/user. A unique StreakEvent session PK prevents duplicate credit.
Tickets are user/purpose/session-bound, expiring and idempotently consumed.
Notifications have monotonic IDs, recipient/actor/target, group, optional detail,
created/read/invalidated server timestamps and recipient/read indexes. Unread
state never exposes other users' events and is filtered by current target access.

Text-only posts use an empty legacy NOT NULL media_key, exposed as a null image.
Test completions retain confirmation_mode=test and physical verification=NULL
(old CHECK retained); API derives verification=test without claiming GPS proof.
Existing V1 historical records are not recredited or assigned fabricated photos.
See [implementation contract](features/SHARED-SOCIAL-TOGETHER-V2.md) for constraints,
venue provenance and dorm-mode semantics. The launcher backs up before upgrading.

## Meal Planner Nutrition and Daily Plan Schedule — 2026-10-12

Migration 0006 adds Food-owned `dish_nutritions` and `daily_plans` tables.
- `dish_nutritions`: dish FK primary key (ON DELETE CASCADE), estimate kcal, protein_g, carb_g, fat_g.
  Separating nutrition into its own table preserves the baseline schema tuple shape of `dishes`,
  preventing regression on migration preservation baseline tests while enriching dishes with nutrition fields.
- `daily_plans`: Integer primary key, user FK (ON DELETE CASCADE), `plan_date` (TEXT, YYYY-MM-DD in Asia/Taipei),
  `target_calories` (INTEGER, default 2000), `meals_json` (TEXT JSON array of meal slots and dish IDs),
  computed nutritional and price totals, `created_at` and `updated_at`. Unique index on `(user_id, plan_date)`.
  All date parsing, time calculations, and macro calculations are strictly server-side.

## Username accounts — 2026-10-11

No DDL/migration change is required. The existing unique normalized identifier
column `users.email` is mapped as ORM `User.username` and stores normalized
usernames for new accounts. Existing email identifiers, UUIDs, password hashes,
sessions, profiles and related records remain unchanged; legacy email identifiers
are accepted as username on login only. API/Profile now use `username`, not
`email`. The ORM's legacy `email` synonym keeps Together's existing email lookup
compatible for old accounts; new users connect/invite through Friend code/ID.
Account creation does not fabricate an email address. Do not rename the physical
column, reset accounts or infer that the original saved DB was upgraded.

## Friend, Follow and audiences — 2026-10-11

Migration 0005 adds Social-owned friend_codes, friendships, follows, blocks and
posts.visibility with NOT NULL DEFAULT private and a three-value constraint.
Existing posts retain old fields and receive private; no connections are inferred
from prior Together sessions. Friendships use canonical sorted pair keys and
requester/status checks. Follow and Block are directed composite-key tables;
the server rejects self relationships and serializes mutable edges. Target and
friend-participant indexes support bounded feeds/lists. No GPS/schema, new auth
role, nutrition, saved plan or shared-memory edit/delete fields are added.

Migration preservation, downgrade/upgrade and default privacy are tested on
disposable databases. See [FRIENDS-SOCIAL.md](features/FRIENDS-SOCIAL.md).
Current local migration/runtime status is recorded in the task handoff; never
infer the saved database has been upgraded solely from source revision changes.

## UI refresh data delivery — 2026-10-11

[UI-REFRESH.md](features/UI-REFRESH.md) adds targets for avatar, dish nutrition,
catalog imagery and saved-day plans. Migration 0004 adds only the Auth-owned
avatars table and preserves every existing table/row. Nutrition/imagery/daily
plan tables are not added; their source/retention decisions remain pending.
The saved DB was backed up under ignored .local/backups then upgraded to 0004;
all original rows and integrity/foreign keys were checked. See
[ui-refresh-database.json](checkpoints/ui-refresh-database.json).

Apply explicitly from backend with .venv/Scripts/python.exe -m alembic upgrade head.
The current API checks revision 0005 and never creates tables on startup.
0001 DDL remains authoritative for Auth/Food; 0002 adds Social/Together tables;
0003 adds confirmation intent and extends active-pair uniqueness to accepted sessions.

| Table | Ownership | Main fields / constraints |
| --- | --- | --- |
| users | Auth | Stable UUID, unique normalized username/legacy identifier stored in `email`, Argon2id hash, bounded name/bio, server UTC creation time |
| auth_sessions | Auth | SHA-256 token digest, user FK, server expiry; user delete cascades |
| avatars | Auth | User FK/primary key, unique random version UUID, generated private media key; user delete cascades; owner-only read/mutation core |
| canteens / dishes | Food | Original integer IDs, prices/diets/tags, FKs, provenance, is_demo; unchanged |
| dish_nutritions | Food | Dish FK primary key (cascade delete), kcal, protein_g, carb_g, fat_g estimates |
| daily_plans | Food | Unique user FK + plan_date, target calories, meals json, server computed macro/price totals |
| posts | Social | UUID, owner FK, caption <=1000, private media key, optional dish/canteen FKs, server timestamp; visibility private/friends/public, default private |
| friend_codes | Social | User FK/primary key, unique 80-bit personal code; own access/rotation |
| friendships | Social | Canonical pair key PK; sorted user FKs; requester one of pair; pending/accepted; server creation time |
| follows / blocks | Social | Owner/target user FKs and composite primary key; no self edge; independent directed relationships |
| together_sessions | Together | Two distinct user FKs, canonical sorted pair key, invited/accepted/completed/cancelled, server times, participant flags/methods, recorded GPS/manual verification, recovery intent |
| streaks | Together | Pair key, nonnegative count, last credited server timestamp |
| streak_events | Together | Session FK/primary key prevents duplicate credit; pair/time and successful recovery flag form audit history |
| memories | Together | Session/owner FKs, append-only photo/caption contribution, server time and private generated media key |

The partial unique index allows one invited OR accepted session per pair.
Cancelled/completed sessions permit a new invitation. There is no automatic expiry.
Mutations acquire BEGIN IMMEDIATE before reading mutable session/pair state, and
commit confirmation/completion/streak/event changes in one transaction.

No raw GPS columns exist. Readings are bounded transient process receipts, valid
for 120 seconds, swept every 15 seconds and cleared on completion/cancellation/
shutdown. A process restart requires fresh GPS readings; manual fallback remains.
No media folder is mounted as public static content.

Migration preservation was tested on a seeded disposable v1 database. During
MVP-COMPLETION the saved DB was upgraded to 0003, preserving users/sessions before
explicit demo insertion. UI-REFRESH subsequently upgraded it to 0004 after backup,
preserving all existing rows. Do not downgrade
or delete the working DB; downgrade tests use disposable fixtures only.

Existing auth/food contracts remain compatible; current source health revision is 0006.
Importer accepts known revisions 0001..0006 and stays insert-only/atomic.
Community requires authentication and is opt-in. No role/admin model or memory
edit/delete was introduced. Current-friend album access is server policy, not
deletion of old memories or fabricated friendships.
