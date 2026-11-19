# LOCAL-MVP schema revision 0018

## Progression — additive head, 2026-11-12

Forward-only **0018**, after **0017**, adds the following tables without changing
existing users, Club preferences, meal logs, posts, captures or Together records.

| Table | Keys / fields / constraints |
| --- | --- |
| progression_ledger | Integer PK; user FK/index; kind/ref; unique(user_id, kind, ref); nonnegative XP; signed coin delta; indexed server occurred_at; private JSON evidence payload. Append-only service writes retain zero-XP capped actions and consumed photo allocations. |
| progression_unlocks | Composite user FK/key PK; source_text; unlocked_at; nullable seen_at (unseen receipts). Common/default ownership is derived rather than inserted for each account. |
| progression_quests | Composite user FK/quest_id PK; completed_at; nullable claimed_at. IDs encode daily/weekly, Taipei period start and definition key. Reward deltas also have ledger idempotency keys. |
| progression_visibility | User FK PK; show_level/show_collection/show_stamps/show_badges default true; show_streaks default false. leaderboard_opt_in stays solely in club_preferences, preserving existing consent. |

Stamps, progress, XP totals, balances and levels are derived from ledger/server
facts; no second meal, follow, friendship, venue, price or nutrition table exists.
Source receipt times control daily caps. Ledger evidence stores dish/venue IDs and
names, verification and capture allocation references, without captions, media keys,
GPS coordinates, calories or spending. Unique source rewards and serialized write
transactions prevent retries, concurrent claims or purchases from granting twice.
Quest completion/claim state and unlock/seen state update in the same transaction
as their ledger/notification changes. Account privacy filters apply at projection.

Startup, explicit local migration/check/provision helpers and catalog import accept
this head. No real or teammate database was upgraded for this task. Upgrade a
private backed-up database with Alembic or scripts/migrate_local.py; downgrades
intentionally refuse to discard earned rewards. Synthetic migration tests cover
fresh schema, metadata agreement, row preservation and foreign-key integrity.
See [SHARED-PROGRESSION](features/SHARED-PROGRESSION.md) for the frozen API/rules.

## Banner crop focus — historical addition, 2026-11-08

Forward-only **0017**, after **0016**, adds non-null integer
`profile_banners.focus_y` with server default 50 and CHECK `focus_y BETWEEN 0 AND 100`.
Existing selections retain their version, revision, file keys and timestamps;
the new column centers their crop by default. SQLite adds the checked column
without rebuilding the table. Focus 0 aligns the top, 100 the bottom, and the
client renders a 4:1 crop. Focus-only PATCH increments the revision but keeps
media versions/files; removal resets focus to 50.

Startup and local migration/health/import helpers now accept head **0017**.
Upgrade explicitly on a private copy with a backup; no saved database was
upgraded for SHARED-PROFILE-BANNER-FOCUS. Physical device acceptance remains open.

## Profile banner — historical addition, 2026-11-08

Forward-only **0016**, after0015, adds `profile_banners`: user FK primary key,
nullable unique UUID version, kind none/image/video, private media/poster keys,
nullable duration_ms, revision >=1 and server updated_at. Existing users receive
no banner or sharing consent implicitly. Removal retains a none/revision tombstone
to reject stale writes. Physical files are normalized under private_media/banners.
No score/follow/like table is duplicated; social totals remain derived.
The current running preview uses an upgraded copy; original0012 and previous
0014/0015 previews remain untouched. Startup/helpers now expect0016.

## Club and meal parties — historical additions, 2026-11-08

Forward-only migrations **0013** (after0012) and **0014** (after0013) and **0015** (after0014) are additive.
Existing accounts, tokens, private media references, dating/chat, attendance and
prior catalog data are preserved. No upgrade was applied to the original saved DB.

| New table | Ownership / keys / constraints |
| --- | --- |
| club_meal_logs | UUID PK; user/dish FKs; unique(user_id, client_key); meal_date; nullable actual_spend_twd 0–100000; immutable catalog snapshot JSON with nullable nutrition/provenance; server created_at; deleted tombstone reserves retry key. User/date indexes. |
| club_preferences | user FK PK; nullable self-declared faculty; leaderboard_opt_in defaults false in service. No imported ranking consent. |
| meal_parties | UUID PK; unique conversation FK to canonical group; owner/canteen FKs; unique(owner_id,client_key); title/note/time; capacity check2–5; status open/cancelled. Owner/time indexes. |
| party_attendance | Composite party/user FK PK; checked_at server timestamp. Idempotent self-confirmation, never GPS proof. |
| character_profiles | User FK PK, model_id, validated avatar appearance JSON, revision >=1 and server updated_at. V3 JSON holds clothing, up to four equipped accessories and three private saved-outfit slots. Clothing, accessories, hair and eyes store a swatch ID or uppercase `#RRGGBB` in `color`. Accent-capable clothing with a custom base can also store an uppercase hex `accent`; omitted accents have no stored key. Legacy reads omit the retired `curse_marks` accessory. An absent row reads as the default avatar at revision 0. See [Avatar API](API.md#club--current-additive-contract-2026-11-08). |

CP, levels, badges, trends and heatmaps are derived by Python; no client-owned
score table or new auth implementation. Photo credit uses Social's module-facing
interface. Party membership remains conversation_members, avoiding a second truth.
Generic group invitations cannot exceed party capacity; host auto-departure cancels
the open event. SQLite write locks serialize capacity, retries and attendance.

Startup/client health and local diagnostic/migration/import helpers expect0016.
The migration helper accepts known0001–0016, privately backs up before a real
upgrade, compares original columns/rows and checks integrity/FKs; do not run it
on saved data as part of browser tests. Synthetic0012/0013 upgrade coverage is in
`backend/tests/test_club_migration.py`. Earlier sections below describe history.



## Opt-in swipe dating — 2026-10-29

Additive forward-only **0012**, down_revision 0011, preserves all prior tables and
records. It deliberately creates no new dating consent or Likes from old data.

| New table | Keys and purpose |
| --- | --- |
| matching_discovery | User FK primary key; enabled boolean, private settings JSON, server consent timestamp |
| matching_swipes | Actor/target FK composite primary key; like/pass check, self-swipe check, unique actor/client_key, server time and invalidated boolean |
| matching_swipe_pairs | Ordered user-pair FK composite primary key, first<second check; unique matching_connections FK, nullable ended_at tombstone |
| matching_candidate_decks | UUID primary key, user FK/index, ordered candidate IDs JSON and server creation time/index |

The ordered pair is retained after Unmatch, preventing rediscovery and duplicate
swipe matches. New swipe matches never populate old matching_slots. Reciprocal
Like, pair, connection, conversation, membership and notification writes use one
SQLite write transaction. Blocking/restricting invalidates pending swipes through
Together's existing interface. Unmatch closes only the dating conversation and
its pending/confirmed dates; it preserves all rows, Social follows/groups and
credit history. New Social chats cannot reopen the closed matching conversation.

Candidate decks expire after 15 minutes and only their owner may page through
them. Regeneration replaces the owner's previous deck. Consent/settings changes
invalidate the owner's deck; live eligibility is also checked for every returned
card. Decks are transient ordering state, not permanent access grants.

Local startup and diagnostic helpers now expect 0012. The migration helper accepts
known revisions 0001–0012, backs up before upgrades and checks original rows,
foreign keys and integrity. The Food importer only adds 0012 to its known-revision
allowlist; catalog input/output is unchanged. Do not apply this task's migration
to the saved developer database without the separately coordinated rollout.

## Account and Together refinement - 2026-10-18

Additive **0011** adds the following without rewriting existing account, follow,
message, meal, attendance, photo or streak records:

| Table | Identity and purpose |
| --- | --- |
| account_customizations | User FK primary key; private preferences and audience-controlled Food Passport JSON |
| match_reveal_receipts | Conversation/user FK composite primary key; server seen_at for an actual matching introduction |
| meal_ticket_consents | Meal/user FK composite primary key; individual public-sharing boolean |
| group_table_boards | Conversation FK primary key; description and nullable signature dish FK |
| group_table_suggestions | UUID primary key; conversation/user FKs, canonical kind/reference, note/time; unique conversation/user/client_key for retry deduplication |
| group_table_votes | Suggestion/user FK composite primary key; at most one current vote per member |

Application transactions serialize updates. Privacy and current group/meal access
are checked at read and mutation time, not captured as a permanent grant in JSON.
Ticket public status is derived from the current confirmed attendee set, individual
consents and current profile access. A ticket never creates another credit event.
Table deletion removes votes before its suggestion; group departures remove access
without rewriting historical meal participation or awarding inherited credit.

0011 downgrade refuses to destroy personalizations/consent. The local migration
helper recognizes revisions 0001-0011, backs up before upgrade and verifies row
preservation. No new revision or saved-data migration is needed for the subsequent
validation, Bibi lifecycle and client-reliability corrections.

## Accounts and Together reform - 2026-10-18

Additive **0008** adds users.is_private, follows.status/created_at, directed
connection_restrictions and reconnection_requests. Accepted legacy friendships
map to two active follows unless hard-blocked; pending friendships map only the
requester's pending direction. Existing one-way follows remain one-way. The
legacy friendships table is retained as history and has no runtime authority.
Follows keep their directed composite primary key, self-follow check and target
index; 0008 adds a target/status index. 0009 adds insert/update status validation
triggers without rebuilding the legacy table.

Additive **0009** creates matching_profiles, matching_queue, conversations,
conversation_members, matching_connections, matching_slots, chat_messages,
group_invitations, bibi_activities, bibi_answers, meal_events, meal_attendance,
meal_credit_ledger and group_streaks. All user/food/parent references use foreign
keys. One matching_slots row per user is the cross-worker uniqueness guard.
Matching transitions occur under SQLite BEGIN IMMEDIATE, including both slots,
queue removals, membership, conversation and notifications in one transaction.

Message, activity and meal retries use unique conversation/creator/client_key
constraints; attendance uses a meal/user primary key. Proposal previous_id is
unique, so a version has only one successor. Plans never overwrite predecessor
place/time; a predecessor remains agreed until the replacement is confirmed.
Credit ledger uses meal/scope as primary key, records successful AND denied
credit attempts, and includes exact attendees. This prevents delayed retries
from earning a point. Existing pair Streak rows and StreakEvent records are
reused and read together with new ledger credit to enforce all existing caps.
Group streaks record event-level credit; ledger attendees determine who actually
participated. New members receive no historical attendance. A leave/rejoin does
not permit confirming an older invitation snapshot.

Private matching criteria and full birth dates appear only in the owner's setup
response. Matching photo files use the existing validated private media store,
with a separately authorized image endpoint. No public static media mount is
introduced. Hidden conversations are closed permanently; clearing/renaming a
chat cannot remove restrictions. Reconnect creates new accessible chat history
on demand and never restores an ended pair streak.

The launcher now accepts recognized 0001-0010 revisions, creates a private
SQLite backup before upgrading and verifies all original rows/columns remain.
Additions are allowed in the preservation comparison because migrated mutual
follows are new legitimate rows. 0008/0009 refuse downgrade; no table or private
history is dropped. Test fixtures start at older revisions on fresh disposable
databases to verify forward preservation without destructive fixture resets.



Additive **0010** creates `group_photos` with a group/conversation primary key,
original uploader FK and private media key. Retaining uploader identity keeps
photo access restrictions correct when group ownership transfers after a hide.
No existing row/table is dropped or rewritten. All 0008-0010 downgrades refuse
instead of destroying private history. The current launcher recognizes 0001-0011.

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
| avatars | Auth | User FK/primary key, unique random version UUID, generated private media key; user delete cascades; owner-only mutations; reads use current profile privacy and block/restriction policy |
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
