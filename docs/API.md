# LOCAL-MVP REST contract

## Progression — frozen v1 contract, 2026-11-12

All routes below use `/api/v1/progress`, bearer authentication and the existing
`{error: {code, message}}` envelope. Contract: [SHARED-PROGRESSION section 6](features/SHARED-PROGRESSION.md).
Rewards come from server records, with SQLite write serialization and an immutable
unique `(user_id, kind, ref)` XP/coin ledger. No endpoint accepts XP, coins, quest
progress, verification status or a reward recipient from a client.

| Method / path | Response / behavior |
| --- | --- |
| GET /me | `{level, xp, xp_into_level, xp_for_next_level, coins, season: {id, xp, tier}, stamps: {dishes, venues, gold}, collection: {unlocked, total}, unseen_unlocks: [Unlock]}`. Season IDs are Taipei `YYYY-MM`; next-level XP is the width of the next level, or 0 at level 50. |
| POST /me/seen | `{keys: [str]}` (at most 100); acknowledges only the caller's unlocks, unknown keys ignored; 204. |
| GET /quests | `{daily: [Quest], weekly: [Quest], resets: {daily, weekly}}`; three of each, deterministic SHA-256 assignment from user/period/pool. Reset timestamps are UTC epoch seconds for Taipei midnight / Monday midnight. |
| POST /quests/{id}/claim | `{quest, granted: {xp, coins}, level_before, level_after, unlocks: [Unlock]}`; unknown/not assigned 404, incomplete/already claimed 409. Retrying never grants twice. |
| GET /stamps | `{venues: [{canteen_id, name, tier, first_at}], dishes: [{dish_id, name, canteen_name, tier, first_at}], milestones: [Milestone]}`. Venue catalog includes uncollected entries (`none`, null date); dish entries are collected stamps. Owner timestamps are UTC seconds. |
| GET /collection | `{items: [{key, item, color, slot, label, rarity, unlocked, equipped, rule: {kind, text, progress, target}, price_coins}]}`. Keys use `item:color`; price is null except shop rules. Existing colorways remain Common/free. |
| POST /shop/{key}/buy | `{key, coins_left}`; unknown 404, non-sale 422, owned/insufficient coins 409. Only Common/Rare can be bought. |
| GET /achievements | `[{id, label, tier, progress, next_target}]`; tier null/bronze/silver/gold, next target null after gold. |
| GET /leaderboard | `scope=friends|faculty|campus`, `period=season|all`; `{items: [{rank, user_id, display_name, level, frame, xp, is_self}], self_rank}`. Defaults friends/season. Ties sort by user ID; absent self rank is null. |
| GET, PUT /visibility | Six booleans: `show_level`, `show_collection`, `show_stamps`, `show_badges` default true; `show_streaks`, `leaderboard_opt_in` default false. PUT accepts partial updates, rejects null/non-booleans/extra fields. Opt-in shares the existing Club preference. |
| GET /users/{id}/public | Only enabled fields from `{level, frame, collection, stamps, badges, streaks}`. Unknown, blocked, restricted or inaccessible private accounts return 404. |

`Unlock = {key, label, rarity, source_text}`. `Quest = {id, period, title,
description, progress, target, status, reward: {xp, coins}}`; status is
active/completed/claimed. `Milestone = {id, label, progress, target, reached,
reward: {xp, unlock_key}}`. Progression API rarity values are always
`common` / `rare` / `epic` / `legendary` / `seasonal`, including collection items,
all unlock receipts, leaderboard frames, public frames and public collection items.
The schema boundary normalizes internal catalog/rule names to these lowercase enums;
visibility-hidden frames remain null on boards and absent on public profiles.
Claim and buy each permit 30 attempts/minute/account with the existing local limiter.
Unclaimed completed quests settle lazily at reset, credited to the closing period.

Self-reported log XP caps at three per Taipei receipt day; post XP caps at two.
A photo bonus needs a consumed camera ticket and an exact same-day dish log, or a
captured Together photo matched once to a same-day log at its venue. Photo/meal
allocations remain reserved in the ledger; Together replacement captures use a
versioned photo reference. Backdated consumption dates do not establish photo proof.
Modern Together credit needs a completed meal and at least two confirmed accepted
attendees; legacy meals need completed GPS proof. Dorm test/manual confirmation
alone grants no verified rewards. Pair milestones count distinct verified Taipei
days, preserving the existing continuity/recovery policy rather than meal counts.
Dish/venue gold upgrades and all Epic/Legendary rules require verified evidence.

All economy values, pools, achievement targets, stamp milestones and unlocks are
in `backend/app/modules/progression/rules.py`. Implementation-defined milestone XP
is 50/100/200/500 for dishes, 75/200 for venues, 100/300/600 for gold; achievement
tiers grant 25/75/150. Regular's first tier gives the first meal another 25 XP.
Season tiers are 500/1500/3000 XP. November/December 2026 lantern colorways unlock
at tier 2 using only their own month's XP, including historical catch-up. Later
months need additional append-only definitions/swatches within outfit-code capacity.
Golden uses existing blazer/tie/hoodie meshes; v3 has no graduation gown/cap assets.

Collection sharing includes count and unlocked item keys/labels/rarities. Public
stamps contain counts and venue tiers without dates or dish history; badge shelves
omit private progress. Streak partner names require both users' streak consent and
profile access. Boards honor level visibility and current profile/block/restriction
policy; campus/faculty require opt-in, friends include self and mutual active
follows. Hidden collection renders `frame: null` on boards. No public payload
contains calories, prices, spending, meal dates or photo references.

Level-ups, unlocks and completed quests create self-addressed notifications using
the existing notification feed and read/summary flows. Source creation hooks keep
ledger credit after deletion; historical records and Planner progress reconcile
on reads. No background worker, cloud account or new dependency is required.

`PUT /api/v1/club/character` aliases the existing revision-checked `/club/avatar`.
Both it and saved-outfit writes enforce `422: This item is locked. <rule>`.
Catalog validation and outfit-code decoding alone never grant ownership. Current
schema head is defined in `app/main.py`; migrate a private DB explicitly.

## BITE Vision — sprint contract v1, clarified 2026-11-12

`POST /api/v1/vision/recognize` requires the normal bearer session and accepts
`{"image_base64": str, "venue_id": int | null}`. The venue hint is optional;
unknown fields are rejected. A `data:image/...;base64,` prefix is accepted.
Images must decode as JPEG, PNG or WebP, within the shared limits in
`app/core/image_policy.py` (5,000,000 decoded bytes). Images are processed in
memory, never stored or logged. Limit: 20 requests/minute/account, process-local.

The response is `{status: "ok" | "unsure", candidates: [...], model_version: str}`.
Each candidate has integer `dish_id`, `name`, `venue` (canteen name), integer
`price_twd`, nullable integer `kcal` and `confidence` between 0 and 1. All display
values come from the catalog. Missing/unavailable dishes and dishes outside an
optional venue are removed; the remaining probabilities are renormalized before
returning up to three candidates in descending confidence order (ties by dish ID).
Renormalization uses all eligible dishes before truncation to three.

Per the leader's 2026-11-12 clarification, `status` is `ok` only if the top
eligible candidate's **raw model probability**, before renormalization, is at
least the recognizer's threshold. Otherwise it is `unsure`. No eligible candidate
returns `unsure` with `[]`; filtering cannot promote a weak prediction to `ok`.

Errors use the existing `{error: {code, message}}` envelope: 401 without a valid
session, 413 for oversized input, 422 for bad images/body fields, 429 for rate
limits, and 503 with `Food recognition is not available yet.` when the local
model is missing or unusable. The model loads lazily once under a lock from
`BITE_VISION_MODEL_DIR`, defaulting to `backend/models/bite-vision/`. Required
files: `backbone.onnx`, `head.npz` (`W`, `b`), and `labels.json` (ordered objects
with `label`, `dish_id`). Optional `metrics.json` supplies `threshold` and
`model_version`; defaults are 0.75 and `bite-vision-unversioned`.

Tests override `app.modules.vision.service.get_recognizer` through FastAPI's
dependency overrides with an object exposing `model_version`, `threshold` and
`predict(PIL.Image.Image) -> list[tuple[int, float]]`. No schema migration or
meal logging change is part of this endpoint. See the
[feature contract](features/SHARED-BITE-VISION.md).

## Profile presentation — current additive contract, 2026-11-08

All routes require the existing bearer session and are relative to `/api/v1`.
The original database is not upgraded implicitly. Current source expects **0018**.

| Endpoint | Request / response and access |
| --- | --- |
| GET /club/profile-summary | Own following/followers/likes totals, derived from active canonical follows and actual received post likes. Block/restriction exclusions match Social. No target-user parameter or invented counters. |
| GET /club/banner | Own kind none/image/video, nullable media_path/poster_path/duration_ms, revision and integer focus_y (0–100, default 50). Absence defaults none, revision 0, focus_y 50. Focus 0 aligns the media top; 100 aligns its bottom. |
| PUT /club/banner | data_base64 up to a banner-only 10,000,000-byte decoded bound (14,000,000-byte request bound on this exact path; all other uploads keep 5 MB / 7 MB); strict nonnegative revision and optional strict focus_y 0–100 (default 50); no actor/URL/MIME trust. JPEG/PNG sanitized locally; GIF/MP4/WebM normalized to H.264 MP4 plus JPEG poster. Source audio/metadata removed. Up to 15s, 4K source, 360 GIF frames and bounded pixel/CPU budgets; 6 changes/min/account and two normalization jobs per process. Validation 422, contention/rate 429, stale revision 409. 45s client timeout for this upload only. |
| DELETE /club/banner?revision=N | Owner from session, compare revision, remove files and keep a none tombstone with incremented revision. Old URLs no longer resolve. |
| PATCH /club/banner/focus | Body `{focus_y, revision}`; required strict integers, focus_y 0–100 and revision >=0. Changes only the signed-in owner's existing banner focus and increments revision; files and versioned URLs remain intact. Stale revision returns 409 before absence checks; no banner at the current revision returns 404. Invalid input returns 422. |
| GET /club/profiles/{uuid}/banner | Banner descriptor only under existing profile permissions; unavailable/private/blocked returns 404. |
| GET /club/banners/{uuid}/{media\|poster} | Versioned protected JPEG or MP4 bytes; no filesystem keys exposed. Existing profile access applies on every request; no-store and nosniff headers. Replaced/removed versions return 404. |

PUT also accepts optional strict integer `focus_y` (0–100, default 50); non-integers
are rejected. All banner descriptors, including permitted Person readers, expose
the saved focus. Removal resets focus to 50. Migration **0017** adds a non-null
integer `profile_banners.focus_y` with server default 50 and CHECK 0–100.
Rendering uses a 4:1 crop and the saved vertical position. The editor supports
vertical dragging and accessible Move up / Move down controls in steps of 10;
selecting a new file resets its preview focus to 50. Focus-only saves use PATCH.
Selection/preview never publishes automatically. Rendering uses a muted loop,
pauses offscreen/background, and falls back to the poster for reduced motion or
playback failure. Own totals do not introduce new public analytics endpoints.

## Club — current additive contract, 2026-11-08

Schema head is **0018**. Endpoints below require the existing bearer session,
are relative to `/api/v1`, and preserve existing route paths. The approved
Appearance v3 contract below supersedes v1/v2 and the example-palette response shape.

| Endpoint | Request / result and access |
| --- | --- |
| POST /food/bibi | prompt 1–500 chars; limit 1–20, default 5. Returns provider local/gemini, validated intent, actual catalog dishes, total and warnings. Six requests/minute per account. Unsupported/invalid hard constraints return no dishes; Gemini cannot weaken explicit budget/diet/protein. |
| GET /club/meals | Own undeleted journal; optional date YYYY-MM-DD, limit 1–500 (default 100). Returns items. |
| POST /club/meals | client_key 1–64 ASCII letters/digits/underscore/hyphen; available dish_id; meal_date no later than server's Taiwan-local today; nullable strict integer actual_spend_twd 0–100000. Returns 201 snapshot, including unknown nutrition and provenance. Identical retry returns original; changed/deleted key 409. |
| DELETE /club/meals/{id} | Own row only, 404 for another actor. Repeat-safe soft deletion, 204; consumed retry keys remain reserved. |
| GET /club/stats | period week/month (7/30 Taiwan-local days). Own spending/nutrition coverage, dated trend, private canteen heatmap, all-time CP/level and derived badges. Partial known_kcal differs from nullable complete total_kcal. |
| GET, PUT /club/preferences | Own optional faculty (80 chars, whitespace normalized) and leaderboard_opt_in (default false). Faculty is self-declared. |
| GET /club/leaderboard | scope campus/faculty; limit 1–100, default 20. Opted-in eligible names/faculty/CP/level only; profile privacy, approved follows, blocks/restrictions apply. Faculty scope without own faculty returns empty. |
| GET /together/parties | Optional canteen_id, offset 0–10000, scope explore/mine, state upcoming/history, date YYYY-MM-DD in Taiwan, meal any/lunch/dinner. Membership/privacy/date/meal filtering precedes 20-row pagination. Explore closes +30min; My plans retains active meals through +2h. History is mine-only: older or cancelled tables. Lunch 10–16h, dinner 16–23h. |
| GET /together/parties/overview | Own next active joined meal through +2h, total eligible upcoming_count and server_time; independent of lobby page/filters. |
| GET /together/parties/{uuid} | Authorized details with host_name/avatar, attendance_state (not_open/open/recorded/closed/cancelled), joinable and current membership/capacity. Unavailable/private/blocked returns 404. conversation_id is member-only. |
| GET /club/wardrobe | Strict v3 catalog (`model_id: bite_avatar_v3`, `version: 3`): male/female body types with boy/girl asset keys and complete portable default outfits; height range and three sliders; six skin tones; ten faces and seven hair styles with mesh/icon/set; hair and eye colours; ordered top/neck/outer/bottom/dress/legwear/shoes slots; 22 items with meshes/tint/colors/requires; empty accessories with seven reserved points; Idle/Wave/Cheer poses. Frozen IDs, item order and palettes follow [SHARED-AVATAR-V3](features/SHARED-AVATAR-V3.md). |
| GET /club/avatar | Own Appearance v3: model_id, body_type, body, skin, face, hair, eyes `{color}`, clothing, empty accessories, pose and revision. No row uses the male default, 170 cm, derived height 45, sliders 50, tone_3, bright, short/black hair, brown eyes, tee/white, wide_pants/black, sneakers/white, Idle and revision 0. Saved outfits are never embedded in Appearance. |
| PUT /club/avatar | V3 without model_id/body.height plus strict nonnegative revision. Existing strict v1/robot request shapes remain accepted and convert to v3 defaults. Catalog IDs/colours and nested fields are validated; dress requires null top/bottom/neck, otherwise both top and bottom are required; tie requires shirt; shoes required, outer/legwear optional; accessories must be empty. Invalid input returns 422 English errors. Server derives height=round((height_cm-145)/55*100). BEGIN IMMEDIATE compare-and-increment; stale revision 409. Saves preserve private outfit slots. |
| GET /club/avatars/{uuid} | Public v3 appearance under canonical profile/block/restriction permissions, otherwise 404. Always height_cm:null with derived height 0–100, including self; exact height is available only through GET /club/avatar. Stored legacy rows convert on read without writes or revision changes. No saved outfits, journal, spending or private photo is included. |
| GET /club/outfits | Owner-only object with exactly three nullable slots. Each saved slot has slot 1–3, name, code, portable outfit and updated_at (Unix seconds). Other users have separate slots; no target-user parameter. |
| PUT /club/outfits/{slot} | Slot 1–3, name 1–30 characters (nonblank), portable v3 outfit using the same catalog validation as avatar saves. Retains model_id, body_type, width/head/proportions, skin, face, hair, eyes, clothing and empty accessories; height_cm/height/pose/revision/extra fields forbidden. Overwrites only this slot and returns it with a 39-character version-7 code. BEGIN IMMEDIATE in existing profile JSON; no schema migration. |
| DELETE /club/outfits/{slot} | Own slot 1–3; idempotent 204. BEGIN IMMEDIATE preserves appearance and other slots; deleting an absent slot need not create a profile. |
| POST /club/outfits/decode | Authenticated body {code}; returns {outfit}. Invalid, tampered, unknown-version/index or oversized code returns 422 with message "This outfit code is not valid." Uses the standard error envelope. Decoding does not save or apply an outfit. |
| GET /together/parties/time-options | Seven Taiwan-local calendar days including today, with English labels; half-hour lunch (10:00–15:30) and dinner (16:00–22:30) slots. Optional date YYYY-MM-DD selects one advertised day, default today; selected-date slots are strictly future and within the existing seven-day POST window. Past/outside dates return 422. |
| GET /together/parties/{uuid}/lobby | Current members only, otherwise 404; existing require_party visibility/block/restriction rules apply. Returns party_id/title/canteen_name/scheduled_at/capacity/status/attendance_state and exactly capacity indexed seats. Host at 0; others by joined_at then user_id; empty member:null. Member fields: user_id/display_name/avatar_path/host/me/checked_in/appearance. All appearances redact height_cm, including self; private-profile attendees' 3D appearances remain visible to eligible fellow members. |
| POST /together/parties | title 1–60, note max240, strict canteen_id, scheduled_at server-relative now through seven days, capacity 2–5 including host, client_key 8–64. Retry-safe create, differing payload 409, canonical group conversation. |
| POST /together/parties/{uuid}/{action} | join/leave/cancel/check-in; membership/capacity/time enforced atomically. Join closes 30min after start; attendance allowed -30min to +2h and is self-declared. Only host cancels; host cannot leave/transfer via generic group routes. |

Party responses add `members_preview: [{display_name, avatar_path}]`, at most
five current members with host first, only for joined viewers; outsiders receive
`[]`. Photo paths retain canonical photo permissions, including in the lobby.
The lobby exception grants 3D appearance access, not private photo binary access.
Existing host profile visibility remains part of `require_party`.

The leader-approved [v3 contract](features/SHARED-AVATAR-V3.md) uses two bundled
base bodies: `male` → `bite-avatar-boy.glb`, `female` → `bite-avatar-girl.glb`.
`body_types[].default` is a complete Outfit without height, pose or revision.
The female default is tone_2, sweet, bob/brown hair, brown eyes, shirt/white,
tie/wine, pleated_skirt/grey and high_tops/white. All sliders default to 50.
Any body may use any catalog face or hair; their boy/girl `set` only groups pickers.
Eyes contain only `color` (brown/black/hazel/blue/green/violet); v2 eye styles are removed.

Clothing slots are ordered top, neck, outer, bottom, dress, legwear, shoes. Only
shoes are unconditionally required: without a dress both top and bottom must be
set; with a dress top, bottom and neck must all be null. Neck ties require the
shirt top. Outerwear and legwear can accompany either combination. All selected
items must match their slots and item-specific colour lists. Accessories must
be `[]` until assets and a later coordinated contract introduce them.

Each catalog item lists all `meshes` to show and a material-name `tint` map:
`color` selects swatch.color; `accent` selects swatch.accent or the existing
light ×0.86 / dark ×1.25 shade rule; `print` selects purple on light colours or
white on dark; hex strings are fixed colours. The hoodie palette has ten colours,
so outfit codes use four bits per clothing colour. Faces identify their mesh;
eye colour tints `Iris`. The catalog and all nested response models forbid extras.

Stored v1/v2 appearances and saved outfits convert on read, retaining body_type,
skin, hair colour, width/head/proportions and owner height. V1 build maps to width,
legs to proportions, and missing head defaults to 50; absent body_type defaults
to male. All other visual choices and stored pose reset to that body's v3 default.
Saved slots keep their name, slot and updated_at, and return a regenerated v7 code
for the converted outfit. Reads do not persist or increment revisions. The next
save writes v3 JSON in the existing character_profiles row; no DB migration.
Legacy robot requests/rows also receive the v3 male default.

New outfit codes use **code version 7**, distinct from catalog version 3. They are
deterministic 39-character `BITE-XXXX-XXXX-XXXX-XXXX-XXXX-XXXX-XXXX` strings using
uppercase Crockford base32 and CRC16-CCITT (initial 0xFFFF). The 105-bit payload in
14 bytes is followed by two checksum bytes and encoded as 28 base32 digits.
Fields, MSB first: version4, body_type1, width7, head7, proportions7, skin3, face4,
hair_style3, hair_color3, eye_color3, then seven item5/color4 pairs in slot order.
Item indices are global and one-based (zero means null, with zero colour); other
indices are zero-based. Leading padding must be zero. Catalog and palette orders
are frozen for this code version. Code versions 2–6 and all other versions are
rejected with the existing generic `This outfit code is not valid.` message.
The decoder checks checksum, version, indices, slot/colour compatibility, clothing
rules and canonical re-encoding. Codes contain no identity, name, exact/derived
height, pose or revision.

Applying a decoded outfit is a client draft operation that preserves the owner's
height, followed by the usual revision-checked avatar save. Slot writes do not
change an existing appearance revision. Saving the first slot without a profile
creates the required revision-1 profile row; refresh GET /club/avatar before
saving a draft that previously had revision 0. Saved slots never appear through
owner/public avatar endpoints or lobby appearances.

CP is now an alias of append-only total XP from the Progression module above.
The level curve is `50 * L * (L - 1)`, capped at level 50. Deletion never removes
earned XP. Journal/stat endpoints accept no target user; nutrition and spending
stay private. Club badges include earned progression achievement tiers.

Party discovery respects host profile access and either-direction blocks or
restrictions for every active member. Existing group invitation routes reject
party membership changes that would bypass the lobby. Blocking/restricting
an attendee automatically cancels a departing host's party. Cancelled chats
remain subject to canonical member access; no dating history is converted.

Bibi defaults to local-only. Optional server variables BIBI_ENABLED, BIBI_API_KEY
and BIBI_MODEL enable the previously authorized provider test integration. Never
place a key in EXPO_PUBLIC variables. Provider receives only the entered request
and fixed taxonomy/instructions; timeout/size/rate bounds and local fallback apply.
No real provider call or billing verification was performed.

Photobooth reuses POST /social/posts and existing fresh camera tickets. It previews
up to four captures and publishes one chosen frame only after explicit audience
and Publish selection; there is no gallery bypass or automatic cross-post.



## Swipe dating and shared-meal dates — 2026-10-29

Schema **0012** adds explicit dating discovery and reciprocal swipes under the
[approved replacement contract](features/TOGETHER-SWIPE-MATCHING.md). All routes
below require the current bearer session and are relative to `/api/v1`.

| Endpoint | Request and behavior |
| --- | --- |
| GET /together/matching/discovery | Own enabled, meal_slots, budget, intent and consented_at; absent consent defaults hidden |
| PUT /together/matching/discovery | Strict enabled boolean; optional meal_slots 0–20 (Mon breakfast through Sun dinner), TWD budget [min,max] 0–10000, intent open/long_term/casual; requires an adult matching profile to enable |
| GET /together/matching/candidates | Optional opaque cursor and limit 1–20 (default 10); returns items, next_cursor, ranking_version; requires enabled discovery (409 otherwise) |
| POST /together/matching/swipes | target_id UUID, decision like/pass, client_key 8–64 chars; saved or matched plus nullable conversation_id; target is not the actor |
| GET /together/matching/matches | Optional opaque cursor and limit 1–50 (default 20); items are authorized swipe-origin conversations, with next_cursor |
| POST /together/matching/matches/{connection_id}/unmatch | Participant-only, repeat-safe closure; returns saved, null conversation_id; cancels pending/confirmed dates without changing Social follows/groups |
| POST /together/matching/queue | Retired: 410; never creates automatic matches |

Profile/catalog routes remain available. Saving a profile does not opt into dating.
Discovery settings are private; candidates expose matching card fields and genuine
shared-food explanations, never incoming Likes, private filters, budgets, schedules
or birth dates. Eligible opted-in viewers may read the matching-specific photo
before a match, separately from avatar/Social permissions. Pausing revokes pre-match
photo access; current matching participants keep authorized reads. After Unmatch,
matching photos stay denied even if a new separate Social conversation exists.

Candidate cursors reference a viewer-owned snapshot, valid for 15 minutes; invalid
syntax is 422, expired/other-viewer snapshots 410. A fresh request without a cursor
replaces that viewer's prior deck. Current eligibility and decisions are rechecked
on each page, swipe and photo read. Match cursors are opaque ordering tokens.

One-sided Likes do not create memberships, chats or notifications. Reciprocal
Likes atomically create one swipe pair, match, conversation, two members and one
notification per participant under SQLite BEGIN IMMEDIATE. There is no new global
per-user match slot. A repeated decision returns its current saved/matched state;
changing a saved decision or reusing its request key for another target/action
returns 409. Unavailable targets/unauthorized matches return neutral 404 errors.
Blocking/restricting invalidates outstanding decisions; old Likes do not resurrect
connections after reconnection. Existing queue GET/DELETE remain legacy read/cleanup.

Conversation responses add nullable `swipe_match_id`, the connection ID used for
Unmatch. New dating views show only swipe-origin matches; existing authorized
legacy records remain stored and are not converted to new consent.

Meal dates reuse POST/GET `/together/conversations/{id}/meals`, proposal
`previous_id` revisions, RSVP accept/decline/cancel and per-user attendance. Both
participants must accept a changed plan, and completion requires both to confirm
actual attendance after its time. The existing 24-hour attendance window,
idempotency, immutable revisions and credit caps remain in force. Unmatched and
unrelated accounts cannot read or mutate those dates. This is self-attested
attendance, not GPS proof. Dating chat hides Bibi, groups and old streak controls.

The ranking version is `meal-reciprocal-v1`: bounded-IDF food vectors, reciprocal
coverage with sparse-evidence shrinkage, optional time/budget/intent compatibility,
and diversity reranking. Details/weights and limitations are in the approved
contract; scores are not exposed as romantic compatibility percentages.

## Account and Together refinement - 2026-10-18

Current schema is **0011**. All routes below require the current bearer session;
inputs forbid extra fields. This section extends the reform and takes precedence
over historical schema numbers below. See
[the refinement contract](features/ACCOUNT-TOGETHER-POLISH.md).

| Method / path (relative to /api/v1) | Behavior |
| --- | --- |
| GET/PUT /auth/preferences | Own persistent Bibi/match/reduced-motion/default-audience/notification preferences; notification settings affect future delivery, never authorization |
| GET/PUT /auth/food-profile | Own Food Passport: visibility, up to 3 favorite dish IDs, 5 shops to try, invitation line <=140 and up to 3 unique prompt answers <=240 |
| GET /auth/food-story-prompts | Maintained prompt IDs and English text |
| GET /social/people/{id}/food-profile | Permitted Passport or null; current account privacy and directed restrictions take precedence; unavailable person returns neutral 404 |
| POST /together/conversations/{id}/food-story | Explicitly copy one own prompt/answer into an authorized chat; client_key deduplicates retries; does not grant Passport access |
| GET/POST /together/conversations/{id}/match-moment | Eligible actual active match introduction / acknowledge per-member receipt; an ordinary friend chat never creates a receipt |
| GET /together/meal-tickets?target=&offset= | Up to 20 consent-filtered tickets with next_offset; own confirmed-attendee copies are private, another profile requires every confirmed attendee's consent and current profile permission |
| PUT /together/meal-tickets/{id}/consent | Confirmed attendee sets own public boolean; cannot grant another person's consent or award streak credit |
| GET/PUT /together/groups/{id}/table | Current group member reads; owner/admin edits description <=240 and optional canonical signature dish |
| POST /together/groups/{id}/table/suggestions | Member proposes canonical dish/shop with note <=240 and retry client_key; at most 100 current suggestions |
| DELETE /together/groups/{id}/table/suggestions/{suggestion} | Proposer or current owner/admin removes the suggestion and its votes |
| PUT /together/groups/{id}/table/suggestions/{suggestion}/vote | Member sets own voted boolean, idempotently; voting is neither RSVP nor attendance |

Passport and new-meal catalog IDs must be strict positive integers fitting SQLite
signed 64-bit storage; invalid input returns 422 rather than a database exception.
Unavailable saved Passport choices remain removable in the client. These are
validation corrections; no schema migration or permission expansion is needed.

Bibi's `template_id=secret_menu` uses category `play`; each answer must include
an available dish_id and nonblank reason <=240. Picks/reasons remain server-held
until every snapshot participant answers. Cancellation/expiry never reveals a
partial answer. Starting another prompt cancels all previous active prompts,
including multiple starts within the same second.

Meal time is entered as a real calendar date in Asia/Taipei. Server time remains
authoritative for future-time validation, RSVP and the 24-hour attendance window.
The client retains chat drafts through transient network errors and clears chat
content/dialogs after current authorization is denied. Read-receipt failure alone
does not discard a successfully loaded conversation. None of these paths claim
GPS verification or change the existing streak/recovery limits.

## Current accounts and Together reform - 2026-10-18

Schema **0011** and [SHARED-ACCOUNTS-TOGETHER](features/SHARED-ACCOUNTS-TOGETHER.md)
supersede the historical independent Friend contract below. Generated
[OpenAPI](openapi.json) contains request and response schemas. All endpoints
below are relative to `/api/v1` and require a bearer session. All protected
responses, including binary photos, use `Cache-Control: no-store`.

| API | Behavior |
| --- | --- |
| GET /social/search?q= | Literal username prefix lookup, 20 per page; directed discovery policy |
| GET /social/people/{id} | Minimal shell; bio only with profile permission |
| POST/DELETE /social/follows/{id} | Own directed follow/request, or unfollow/cancel |
| POST /social/follow-requests/{id}/accept | Approve only the incoming direction; never auto-follow back |
| DELETE /social/follow-requests/{id} | Decline incoming request |
| DELETE /social/followers/{id} | Remove only that incoming follower |
| GET /social/connections?group= | Own friends/incoming/outgoing/following/followers/blocked, bounded pages |
| GET /social/counts | Counts derived from active, accessible follows |
| PUT /social/privacy | is_private; approve_pending=true required for private-to-public consent |
| POST /social/friends | Existing friend-code entry now creates only the caller's directed follow |
| DELETE /social/friends/{id} | Compatibility alias for unfollow, not reciprocal deletion |
| POST /social/restrictions/{id} | End connection, close DMs, cancel future plans and leave shared groups |
| GET /social/reconnections | Limited incoming reconnection invitations, no profile/DM access |
| POST /social/reconnections/{id} | Owner-only reconnection request; repeat pending is idempotent |
| POST /social/reconnections/{id}/{accept,decline,cancel} | Recipient accept/decline, sender cancel; revalidate all restrictions |
| GET/PUT /together/matching/profile | Own saved card and private age/gender criteria |
| GET /together/matching/catalog | Existing catalog IDs and food tags; no candidate directory |
| GET/POST/DELETE /together/matching/queue | Status/join/cancel; explicit share_matching_card consent; 30-minute expiry |
| GET /together/matching/photos/{id}/image | Owner or currently authorized matching/direct-chat participant only |
| GET /together/conversations | Current accessible chats, 50 per page |
| POST /together/conversations/direct | Friends only; reuse current chat, never reopen hidden closed chats |
| GET /together/conversations/{id} | Revalidated membership, card, shared favorites and unread count |
| GET/POST /together/conversations/{id}/messages | Ordered cursor history/send; client_key deduplicates sends |
| POST /together/conversations/{id}/read | Monotonic read watermark bounded by actual chat messages |
| GET/POST /together/conversations/{id}/activities | Bibi templates, current activities and new prompt |
| POST /together/conversations/{id}/activities/{activity}/answer | Store own answer; serialize none before reveal |
| POST /together/conversations/{id}/activities/{activity}/cancel | Skip/cancel without preventing chat |
| POST /together/groups | Optional name/photo, friend IDs, retry client_key; invitees are not members yet |
| GET /together/groups/{id}/image | Current member and original-uploader restriction checks; authenticated private image |
| GET/POST /together/groups/{id}/invitations | Owner/admin pending list; members invite only their friends |
| GET /together/group-invitations | Current eligible incoming group invitations |
| POST /together/groups/{id}/invitations/{accept,decline,cancel} | Revalidate friendship/current members/expiry; cancel uses target query |
| POST /together/groups/{id}/leave | Leave; deterministic succession, archive when empty |
| DELETE /together/groups/{id}/members/{user} | Owner/admin removal, owner protected |
| POST /together/groups/{id}/role | Owner assigns admin/member or transfers ownership |
| GET/POST /together/conversations/{id}/meals | Plans and versioned proposals; canonical food references |
| POST /together/conversations/{id}/meals/{meal}/rsvp/{accept,decline,cancel} | Individual RSVP; host cancellation |
| POST /together/conversations/{id}/meals/{meal}/attendance | Own accepted attendance after start; optional recovery request |

No actor/sender ID, credited amount or completion timestamp is accepted from the
client. Input objects forbid extra fields. Unknown/inaccessible people, chats
and hidden content return a neutral unavailable response. Group history retains
other members' messages but redacts restricted authors and meal/answer metadata.
Notifications recheck current target access; reconnection is a narrow invitation
exception exposing only decision information while normal access stays closed.

Text is limited to 2,000 characters/message, 500/answer, 300/meal note and
240/matching bio. Messages use `before`/`after` cursors with a default page of 40.
Activities expire after 24 hours; group invitations after 7 days. Reconnection
retries after decline/cancel require a 24-hour cooldown; duplicate pending
requests never produce more notifications. Group reinvitations have a 1-hour
cooldown. Matching requires adulthood (18-100), at least one available catalog
preference, mutual age/gender eligibility and no existing friend/slot/restriction.
Dietary requirements are shared preferences, not allergy verification.



## Current Social/Together V2 contract — 2026-10-15

Schema0007 and the following changes supersede the older Social/Together rows
and manual-fallback descriptions below. See the
[implementation contract](features/SHARED-SOCIAL-TOGETHER-V2.md) for full state,
provenance, privacy and temporary dorm-mode rules. All paths below use /api/v1;
all require Bearer except /health. Generated OpenAPI is authoritative.

| Method / path | Input / result |
| --- | --- |
| GET /health | status, schema_version=0007, together_confirmation_mode=gps or test |
| GET /food/canteens | Existing fields plus gps_enabled; no user's coordinates |
| GET /food/shops?canteen_id=ID | Sourced optional shops belonging to the canteen |
| POST /capture/tickets | purpose=blog/question/together; Together also session_id; 201 id/expires_at |
| POST /social/posts | purpose, nonblank caption<=1000, visibility default private, optional venue/shop/dish; blog needs image_base64+capture_ticket; question optional photo; poll requires2–4 poll_options and no image; 201 Post |
| GET /social/posts/{id} | Exact currently readable post; image_path nullable, purpose, likes/counts/poll/venue fields |
| POST /social/posts/{id}/like; DELETE same | Idempotent like/unlike, updated Post |
| POST /social/posts/{id}/vote | option_id; inserts or changes own vote; aggregate results hidden until own vote |
| GET/POST /social/posts/{id}/comments | offset/limit; POST text, 201 Comment |
| GET/DELETE /social/posts/{id}/comments/{comment_id} | Exact comment; delete own only, 204 |
| GET /social/people/{user_id} | Exact current relationship target for notification navigation |
| POST /together/sessions | friend_id (or legacy account email) and mandatory configured canteen_id; 201 Session |
| GET /together/sessions/{id} | Exact participant-readable session and currently permitted photos/shop names |
| POST /together/sessions/{id}/confirm | method=gps+location {latitude,longitude,accuracy<=50}, or method=test without location only for server-created test meals while dorm mode is enabled; optional recover; never completes before photos |
| POST /together/sessions/{id}/venue-change | canteen_id, venue_version; before first confirmation |
| POST /together/sessions/{id}/venue-change/{change_id}/accept | Counterpart only; version/lock checks |
| DELETE /together/sessions/{id}/venue-change/{change_id} | Reject/withdraw pending proposal |
| POST /together/sessions/{id}/shop | shop_id; own one-time choice after venue lock, optional after completion |
| POST /together/sessions/{id}/photos | capture_ticket, image_base64; 200 updated Session; one square camera photo/person, both fresh photos complete atomically |
| GET /together/photos/{id}/image | Participant plus current accepted friendship; private JPEG |
| GET /together/sessions/{id}/memories; GET /together/memories/{id}/image | Historical albums remain readable; POST legacy memory uploads now409 |
| GET /notifications | cursor or after, unread_only, limit1..50; items,next_cursor,watermark |
| GET /notifications/summary | total/social/together/incoming,watermark, unread counts by target/kind |
| POST /notifications/read | ids1..100, authenticated recipient only; updated Summary |
| POST /notifications/read-all | watermark and optional group social/together; only events<=watermark; updated Summary |

Session adds policy_version, confirmation_mode, canteen_id/name, venue_version,
venue_locked, gps_ready, gps_expires_at, photos, shops, venue_change. gps_ready /
gps_expires_at describe mutual confirmation freshness in test mode too; they do
not claim GPS proof there. Completed test meals return verification=test.
Client-supplied policy/mode/owner/time/credit fields are rejected. GPS failure
keeps pending; first valid individual confirmation locks the venue permanently.
Auth/Friend/Block gates and protected binary routes remain server-owned.

Media decode/size errors remain422, missing auth401, wrong actor403, unavailable
target404, stale/wrong state409. Old V1 pending invite accepts return409 and
require cancel/reinvite. Current post deletion also removes its reactions and
invalidates associated notifications. Image bytes and precise user GPS are not
included in notification content.

## UI refresh delivery and planned extensions — 2026-10-11

[UI-REFRESH.md](features/UI-REFRESH.md) requires Profile avatar and daily selected
plan nutrition, plus reviewed catalog imagery for the new Discover layout.
Avatar endpoints and nullable Profile.avatar_path are implemented below.
As approved on 2026-10-18, other readers use current profile privacy/restrictions.
Nutrition provenance/servings/partial totals and
private saved-day plan read/replace/retention remain pending product choices;
there are no new nutrition/daily-plan endpoints in this slice.

Prefix: /api/v1. FastAPI/Pydantic schemas are authoritative.
Runtime generated OpenAPI: http://localhost:8000/openapi.json; interactive docs: /docs.
Client mapping: apps/client/src/api/types.ts. Export actual OpenAPI with scripts/export_openapi.py; review
manual TypeScript types against the generated docs/openapi.json. API behavior is covered by actual backend/HTTP/browser checks; see VERIFICATION.md.

| Method / path | Body / parameters | Success | Permissions and errors |
| --- | --- | --- | --- |
| GET /health | none | status=ok, schema_version=0011 | Public; unmigrated DB prevents startup |
| POST /auth/register | username, password; optional display_name for API compatibility | 201 session + own profile | Public; 409 duplicate username, 422 invalid, 429 throttle |
| POST /auth/login | username, password | 200 session + own profile | Public; 401 invalid, 422 invalid, 429 throttle |
| POST /auth/logout | none | 204 empty | Bearer; revokes only current session; 401 missing/expired |
| GET /auth/me | none | Own profile | Bearer; 401 missing/expired/revoked |
| PATCH /auth/me | display_name, optional bio | Updated own profile | Bearer; 401 auth, 422 invalid/extra fields |
| POST /auth/me/avatar | image_base64 only | Own Profile with new avatar_path | Bearer; owner from token; 413 body limit, 422 image/extra fields |
| DELETE /auth/me/avatar | none | Own Profile with avatar_path=null | Bearer; idempotent, revokes old image identifier |
| GET /auth/avatars/{version}/image | none | Metadata-free JPEG | Bearer; owner, public-profile reader or approved private follower; current block/restriction denies; 404 missing/stale/unauthorized |
| GET /food/canteens | none | Canteen array sorted by name/id | Bearer; 401 auth |
| GET /food/dishes | q, canteen_id, diet, min_price_twd, max_price_twd, tag, sort_by, offset, limit | DishPage (items contain optional kcal, protein_g, carb_g, fat_g) | Bearer; 401 auth, 422 invalid |
| POST /food/planner | budget_twd, meals, diet, preferred_tags, optional canteen_id, mode (balanced/budget/nutrition/calories/survival), target_calories | PlannerResponse | Bearer; 401 auth, 422 invalid/catalog too large |
| GET /food/plans/daily | date (YYYY-MM-DD in Asia/Taipei) | DailyPlanResponse or 200 null | Bearer; 401 auth, 422 invalid date |
| PUT /food/plans/daily | plan_date, target_calories, meals [{slot, dish_ids, note}] | DailyPlanResponse | Bearer; 401 auth, 422 invalid |
| DELETE /food/plans/daily | date (YYYY-MM-DD in Asia/Taipei) | 204 empty | Bearer; 401 auth, 422 invalid date |
| GET /food/plans/schedule | start_date, end_date (max 31 days) | DayScheduleSummary[] | Bearer; 401 auth, 422 invalid date range |

## Input bounds and filter behavior

Avatar uploads reuse the 7 MB request / 5 MB decoded JPEG/PNG image policy,
strip EXIF/location metadata and generate private JPEG keys. Avatar mutations
serialize with SQLite BEGIN IMMEDIATE. Rollback removes the new file and preserves
the old avatar; successful replacement/removal cleans up the old file. No user ID,
path, media key or timestamp can be supplied by the client.

New username: 3..30 ASCII letters/digits/dots/underscores, starts with a letter
or digit, trimmed and normalized lower-case; uniqueness is case-insensitive
through normalization. Password 10..128 characters, never trimmed or lowercased.
New registration needs only username/password; display_name defaults to username
and can be edited through Profile. The optional API display_name is nonblank
and <=60; bio <=240. Registration/login/profile reject extra fields, including
email in auth bodies. Legacy accounts may supply their previous email (<=254)
as username on login only; new registration rejects email-shaped usernames.
User ID is never an input to identity or profile ownership. No username/password
change or password-recovery endpoint is added.

Search <=100 characters, trimmed; literal substring matching on dish name,
description or canteen name. Wildcards escaped and SQL parameters bound.
Unavailable dishes excluded. Vegetarian includes vegan; vegan excludes vegetarian
and omnivore. Missing/unknown canteen produces an empty dish page.
Price filter 1..3000 TWD for min_price_twd and max_price_twd; min_price_twd must be <= max_price_twd when both provided.
Tags: optional single tag filter from rice/noodles/soup/light/comfort.
Sorting: sort_by one of id (default), price_asc, price_desc, name. Deterministic tie-breaking orders by dish ID ascending.
Offset 0..100000; limit 1..100, default 20. Filtering and sorting apply before pagination.
Canteens are a small local catalog without pagination.

Planner: budget whole integer 1..3000 TWD, meals 1..3, diet any/vegetarian/vegan.
Tags: rice/noodles/soup/light/comfort, at most 5. Hard diet/budget/availability
filters; 300 eligible-dish cap returns explicit 422 requiring narrower filters.
Supports multi-objective optimization via `mode`:
- `balanced` (default): maximizes tag matches, then minimizes cost.
- `budget`: minimizes cost first.
- `nutrition`: maximizes protein per TWD.
- `calories`: minimizes deviation from `target_calories` (500..5000 kcal).
- `survival`: End-of-month student survival mode (maximizes kcal per TWD).
Dynamic programming scores candidate meal combinations and breaks ties deterministically
by dish IDs. Exactly the requested number of distinct dishes.
Up to 3 alternatives with distinct total costs. No-match is a successful 200 with
options=[] and no_match_reason; no fallback fabricated food or nutrition claim.
A combination is a shopping suggestion, not a nutrition/allergy guarantee.

Daily plan schedule:
Dates are formatted as YYYY-MM-DD in Asia/Taipei timezone.
Users can save a meal plan for a specific date with meal slots (breakfast, lunch, dinner, snack),
subtotal calories, and macros calculated server-side.
Schedule summary returns daily counts and totals for up to 31 days.

## Output shapes

Profile: id UUID, username, display_name, bio, created_at UTC epoch seconds,
avatar_path nullable relative /auth/avatars/{version}/image. Version is random;
paths never carry tokens. Registration/login/me/profile updates return this field.
Person summaries and conversation members also include nullable `avatar_path`;
posts/comments include nullable `author_avatar_path`. Metadata and binary reads
both enforce current profile privacy and either direction of block/restriction.
Unknown, removed, replaced and no-longer-authorized versions return neutral 404;
anonymous reads remain 401. Pending requests, group membership and active matching
do not grant private avatar access. Matching-card photos are separately consented.

The authenticated client page `/person?id=<user UUID>` uses the existing
`GET /social/people/{identifier}` Person contract for another user's Bio page.
No additional account directory or profile API is introduced. It renders `bio`
only when `can_view_content` permits; private pending/restricted shells retain
null bio/avatar. Unknown/blocked targets remain neutral 404. The owner's identity
links to the existing editable `/profile` page instead of a self-person lookup.
Session: access_token, token_type=bearer, expires_at UTC epoch seconds, user Profile.
Canteen: id, name, area, description, source, is_demo.
Dish: id, canteen_id, name, description, price_twd, diet, tags, available,
source, is_demo, nested canteen, optional kcal, protein_g, carb_g, fat_g.
DishPage: items, total, offset, limit.
Plan: dishes, total_twd, remaining_twd, preference_matches, explanation, total_kcal, total_protein_g, total_carb_g, total_fat_g.
PlannerResponse: budget_twd, meals, options, no_match_reason, mode, target_calories.
DailyPlanResponse: id, user_id, plan_date, target_calories, total_price_twd, total_kcal, total_protein_g, total_carb_g, total_fat_g, meals, created_at, updated_at.
DayScheduleSummary: plan_date, has_plan, total_price_twd, total_kcal, meals_count.

Errors: { "error": { "code": "401", "message": "Please sign in again" } }.
Validation adds fields [{field, message}], code=validation. Submitted input,
passwords and tokens are not echoed. 401 includes WWW-Authenticate: Bearer when
session authentication fails. 429 includes Retry-After: 60. API responses use
Cache-Control: no-store and X-Content-Type-Options: nosniff.

## Local security and session behavior

Argon2id password hashes; random 256-bit tokens, stored as SHA-256 digests.
Session lifetime default 8 hours (configurable 1..24). Logout revokes one session;
expiry enforced server-side. Login prunes expired sessions. No JWT signing secret
or cloud account is required. Bounded process-local 10/IP/minute authentication
limiter is tested separately; route integration is covered by FastAPI tests.

Native client persists token/expiry only with Expo SecureStore; browser uses
memory-only sessions and signs out on refresh. Network errors preserve a valid
stored session for retry. Logout requires reachable server to revoke; expired
or revoked sessions clear client auth. Stale responses cannot clear a newer token.

## Social audiences, relationships and Together

All endpoints require bearer authentication. Unauthorized/private identifiers use
404 to avoid exposing records. Errors use the same safe ErrorResponse envelope.
Photo JSON bodies are capped at 7 MB before parsing, including chunked requests;
decoded images are capped at 5,000,000 bytes.

| Method / path | Input | Success / permissions |
| --- | --- | --- |
| GET /social/posts | offset 0..100000, limit 1..50 (default 20), scope=own/following/friends/community (default own) | Post[] newest first; audience and either-direction block enforced |
| POST /social/posts | image_base64, caption <=1000, optional positive dish_id/canteen_id, visibility=private/friends/public (default private) | 201 Post; server owner/time, valid matching food refs |
| PATCH /social/posts/{id}/audience | visibility=private/friends/public, no extra fields | Owner-only Post; old posts stay private until explicit change |
| GET /social/posts/{id}/image | none | JPEG bytes; same audience/block policy as feed, no-store |
| DELETE /social/posts/{id} | none | 204; only owner, also removes photo |
| GET /together/sessions | offset/limit as above | Participant-only SessionResponse[], newest first |
| POST /together/sessions | Exactly one of email <=254 or friend_id UUID | 201 invited session; current accepted Friend required; no self-invite; 409 active pair |
| POST /together/sessions/{id}/accept | none | Only invitee AND current Friend; repeated accepted request is idempotent |
| POST /together/sessions/{id}/cancel | none | Either participant before completion; repeat cancellation is idempotent |
| POST /together/sessions/{id}/confirm | method=manual/gps, optional location, recover boolean | Current Friend + accepted session; both confirmations complete; completed retry unchanged while friends |
| GET /together/streaks | none | Own pair summaries: partner_id/name, count, last_credit_at, state, recovery_uses_remaining |
| GET /together/sessions/{id}/memories | offset/limit as above | Original participant AND current Friend; MemoryResponse[] |
| POST /together/sessions/{id}/memories | image_base64, caption <=1000 | 201 append-only contribution; completed session + participant + current Friend required |
| GET /together/memories/{id}/image | none | Original participant AND current Friend; JPEG bytes |

All relationship endpoints below require bearer authentication and no-store.
Target IDs are UUIDs; self follow/friend/block is 422. Person summaries contain
user_id/display_name/friend_status/following/followed_by/blocked and a nullable,
permission-filtered avatar_path; no emails or friend codes. Missing/blocked
request targets use 404. Minimal private/restriction shells never disclose an
unauthorized avatar path.

| Method / path | Input | Success / permissions |
| --- | --- | --- |
| GET /social/friend-code | none | Own {code,qr_path}; random 20 uppercase hex chars, 80-bit code |
| POST /social/friend-code/rotate | none | Own new code; old code stops working; relationships retained |
| GET /social/friend-code/image | none | Own locally generated PNG; code only, not an auth token |
| GET /social/connections | group=friends/incoming/outgoing/following/followers/blocked, offset/limit as above | Caller-specific paginated Person[]; no global directory |
| POST /social/friends | code (20 hex chars; grouped form accepted), extra fields forbidden | 201 Person; pending request; duplicate/crossed request never auto-accepts |
| POST /social/friends/{user_id}/accept | none | Person; only recipient accepts; sender gets 403 |
| DELETE /social/friends/{user_id} | none | 204; decline/cancel/unfriend caller's relationship, idempotent |
| POST /social/follows/{user_id} | none | Person; one-way, idempotent, no Friend privilege |
| DELETE /social/follows/{user_id} | none | 204 caller's follow only, idempotent |
| POST /social/blocks/{user_id} | none | 204 caller's block; removes friendship and both follows atomically |
| DELETE /social/blocks/{user_id} | none | 204 caller's block only; never restores relationships |

Private is owner-only. Friends requires current accepted friendship. Public maps
to the UI label Community and means every signed-in BITE account, without NTHU
membership verification or anonymous reading. Following contains followed
authors' Community posts only; Friends contains friends' Friends/Community posts.
Block hides other-user posts in both directions and prevents new relationships
and Together actions. Unfriend/block revokes historical album access; rows/files
and original participant meal/streak history are retained. Pending sessions can
still be cancelled without friendship. Reconnecting restores participant albums.

Photo base64 decodes to <=5,000,000 bytes of JPEG/PNG (up to 6,666,668 base64
characters inside a <=7,000,000-byte JSON request). There is no 16 MP application
ceiling; Pillow's decompression-bomb safeguards remain. Metadata is removed.
Original/cropped resolution is retained when the JPEG fits 5 MB, using quality
95 first, then 92/88/84; only an output still over budget is scaled proportionally.
There is no fixed 1600 px storage ceiling. Filenames are generated. Media keys/owner IDs
are never accepted from the client. No static upload mount or token-bearing URL.
Posts default to private. Moderation operations and memory edit/delete remain
unapproved and are not offered; broad public release is not established.

SessionResponse: id, inviter_id, invitee_id, partner_name, status, created_at,
completed_at, inviter_confirmed, invitee_confirmed, verification, recovery_requested,
credited, recovered, friendship_active. Post: id/caption/created_at/dish_id/canteen_id/
visibility/image_path/owner_id/author_name/following_author.
MemoryResponse: id/session_id/contributor_name/caption/created_at/image_path.
Returned image_path is relative to /api/v1; client fetches it with bearer headers.

GPS requires finite latitude (-90..90), longitude (-180..180), accuracy (0..50m).
Optional food reference IDs must fit a positive signed SQLite 64-bit integer.
Manual requests omit location entirely. The server stamps receipt time, requires
both readings <=120 seconds old and distance <=100m, and still requires mutual
confirmation. Stale/distant readings yield actionable 409 and no completion/credit.
Either participant's manual method yields explicitly manual verification. Readings
are process-local, never stored in SQLite/responses/logs, swept every 15 seconds
(maximum idle retention about 135 seconds) and cleared on completion/cancel/shutdown.
After server restart, GPS needs fresh readings.

Pair mutations serialize with SQLite BEGIN IMMEDIATE. Successful completion and
optional credit are atomic. One credited event/session, >=3h between credits,
<=3 credits per Taiwan-local day. Only credit updates the 72h deadline. At exactly
72h continuity is active; >72h through exactly 120h is recoverable; >120h expires.
recover=true selects recovery intent without spending a use. Completion spends a
use only if recovery succeeds, adds one count, and records immutable recovery=true.
At most two uses per pair per Taiwan-local completion month. Ineligible/unselected/
exhausted/expired recovery starts a new count at the next eligible credit; a
non-creditable completion does not move the deadline or spend a use.

All identity and event times derive from server auth/clock. Client user/time/credit
claims and extra fields are rejected. GPS is a location-reading comparison,
not identity proof. Native GPS adapter/device verification remains outstanding.

## Local test account

scripts/create_test_account.py provisions test.account@example.com exclusively
through the existing health/register/login/me/logout routes. It generates and
preserves a local password in ignored .local/test-account.json; no tokens are
persisted. An existing conflicting account is never reset. No public seed or
elevation endpoint, API contract change, or schema migration was added.
Authenticated-user access is the highest permission currently implemented.
Administrator capabilities require a separately approved policy.


Legacy login emails are not public usernames: people/search responses never
expose an email-shaped legacy identifier. Those accounts retain login and
code/QR connections. Legacy meal lookup by email or known user ID returns the
same neutral unavailable response for a restricted pair as for an unknown account.
