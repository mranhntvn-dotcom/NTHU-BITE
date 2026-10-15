# LOCAL-MVP REST contract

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
Own-avatar endpoints and nullable Profile.avatar_path are now implemented below.
Partner reads remain undecided. Nutrition provenance/servings/partial totals and
private saved-day plan read/replace/retention remain pending product choices;
there are no new nutrition/daily-plan endpoints in this slice.

Prefix: /api/v1. FastAPI/Pydantic schemas are authoritative.
Runtime generated OpenAPI: http://localhost:8000/openapi.json; interactive docs: /docs.
Client mapping: apps/client/src/api/types.ts. Export actual OpenAPI with scripts/export_openapi.py; review
manual TypeScript types against the generated docs/openapi.json. API behavior is covered by actual backend/HTTP/browser checks; see VERIFICATION.md.

| Method / path | Body / parameters | Success | Permissions and errors |
| --- | --- | --- | --- |
| GET /health | none | status=ok, schema_version=0006 | Public; unmigrated DB prevents startup |
| POST /auth/register | username, password; optional display_name for API compatibility | 201 session + own profile | Public; 409 duplicate username, 422 invalid, 429 throttle |
| POST /auth/login | username, password | 200 session + own profile | Public; 401 invalid, 422 invalid, 429 throttle |
| POST /auth/logout | none | 204 empty | Bearer; revokes only current session; 401 missing/expired |
| GET /auth/me | none | Own profile | Bearer; 401 missing/expired/revoked |
| PATCH /auth/me | display_name, optional bio | Updated own profile | Bearer; 401 auth, 422 invalid/extra fields |
| POST /auth/me/avatar | image_base64 only | Own Profile with new avatar_path | Bearer; owner from token; 413 body limit, 422 image/extra fields |
| DELETE /auth/me/avatar | none | Own Profile with avatar_path=null | Bearer; idempotent, revokes old image identifier |
| GET /auth/avatars/{version}/image | none | Metadata-free JPEG | Bearer; current owner only; 404 missing/stale/unauthorized; partner reads pending |
| GET /food/canteens | none | Canteen array sorted by name/id | Bearer; 401 auth |
| GET /food/dishes | q, canteen_id, diet, min_price_twd, max_price_twd, tag, sort_by, offset, limit | DishPage (items contain optional kcal, protein_g, carb_g, fat_g) | Bearer; 401 auth, 422 invalid |
| POST /food/planner | budget_twd, meals, diet, preferred_tags, optional canteen_id, mode (balanced/budget/nutrition/calories/survival), target_calories | PlannerResponse | Bearer; 401 auth, 422 invalid/catalog too large |
| GET /food/plans/daily | date (YYYY-MM-DD in Asia/Taipei) | DailyPlanResponse or 200 null | Bearer; 401 auth, 422 invalid date |
| PUT /food/plans/daily | plan_date, target_calories, meals [{slot, dish_ids, note}] | DailyPlanResponse | Bearer; 401 auth, 422 invalid |
| DELETE /food/plans/daily | date (YYYY-MM-DD in Asia/Taipei) | 204 empty | Bearer; 401 auth, 422 invalid date |
| GET /food/plans/schedule | start_date, end_date (max 31 days) | DayScheduleSummary[] | Bearer; 401 auth, 422 invalid date range |

## Input bounds and filter behavior

Avatar uploads reuse the 3 MB request / 2 MB decoded / 16 MP JPEG/PNG image policy,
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
Photo JSON bodies are capped at 3 MB before parsing, including chunked requests.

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
user_id/display_name/friend_status/following/followed_by/blocked; no emails,
codes or other users' avatar paths. Missing/blocked request targets use 404.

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

Photo base64 decodes to <=2 MB JPEG/PNG and <=16 megapixels. Metadata is removed,
images resize to at most 1600x1600, filenames are generated. Media keys/owner IDs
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
