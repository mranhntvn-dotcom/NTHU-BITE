# LOCAL-MVP REST contract

Prefix: /api/v1. FastAPI/Pydantic schemas are authoritative.
Runtime generated OpenAPI: http://localhost:8000/openapi.json; interactive docs: /docs.
Client mapping: apps/client/src/api/types.ts. No generated spec is claimed available
until backend dependencies are installed; use scripts/export_openapi.py then review
manual TS types against it. The source is written; API behavior remains unverified.

| Method / path | Body / parameters | Success | Permissions and errors |
| --- | --- | --- | --- |
| GET /health | none | status=ok, schema_version=0001 | Public; unmigrated DB prevents startup |
| POST /auth/register | email, password, display_name | 201 session + own profile | Public; 409 duplicate, 422 invalid, 429 throttle |
| POST /auth/login | email, password | 200 session + own profile | Public; 401 invalid, 422 invalid, 429 throttle |
| POST /auth/logout | none | 204 empty | Bearer; revokes only current session; 401 missing/expired |
| GET /auth/me | none | Own profile | Bearer; 401 missing/expired/revoked |
| PATCH /auth/me | display_name, optional bio | Updated own profile | Bearer; 401 auth, 422 invalid/extra fields |
| GET /food/canteens | none | Canteen array sorted by name/id | Bearer; 401 auth |
| GET /food/dishes | q, canteen_id, diet, max_price_twd, offset, limit | DishPage | Bearer; 401 auth, 422 invalid |
| POST /food/planner | budget_twd, meals, diet, preferred_tags, optional canteen_id | PlannerResponse | Bearer; 401 auth, 422 invalid/catalog too large |

## Input bounds and filter behavior

Email <=254, normalized lower-case; password 10..128; name nonblank <=60;
bio <=240. Registration/login/profile reject extra fields. User ID is never
an input to identity or profile ownership. No email/password change endpoint.

Search <=100 characters, trimmed; literal substring matching on dish name,
description or canteen name. Wildcards escaped and SQL parameters bound.
Unavailable dishes excluded. Vegetarian includes vegan; vegan excludes vegetarian
and omnivore. Missing/unknown canteen produces an empty dish page.
Price filter 1..3000 TWD; offset 0..100000; limit 1..100, default 20.
Dish order is stable by ID. Canteens are a small local catalog without pagination.

Planner: budget whole integer 1..3000 TWD, meals 1..3, diet any/vegetarian/vegan.
Tags: rice/noodles/soup/light/comfort, at most 5. Hard diet/budget/availability
filters; 300 eligible-dish cap returns explicit 422 requiring narrower filters.
Dynamic programming maximizes additive preferred-tag matches, then minimizes
cost, then orders by dish IDs. Exactly the requested number of distinct dishes.
Up to 3 alternatives with distinct total costs. No-match is a successful 200 with
options=[] and no_match_reason; no fallback fabricated food or nutrition claim.
A combination is a shopping suggestion, not a nutrition/allergy guarantee.

## Output shapes

Profile: id UUID, email, display_name, bio, created_at UTC epoch seconds.
Session: access_token, token_type=bearer, expires_at UTC epoch seconds, user Profile.
Canteen: id, name, area, description, source, is_demo.
Dish: id, canteen_id, name, description, price_twd, diet, tags, available,
source, is_demo, nested canteen.
DishPage: items, total, offset, limit.
Plan: dishes, total_twd, remaining_twd, preference_matches, explanation.
PlannerResponse: budget_twd, meals, options, no_match_reason.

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
limiter is tested separately; route integration still needs FastAPI tests.

Native client persists token/expiry only with Expo SecureStore; browser uses
memory-only sessions and signs out on refresh. Network errors preserve a valid
stored session for retry. Logout requires reachable server to revoke; expired
or revoked sessions clear client auth. Stale responses cannot clear a newer token.

No Social, Together, media, GPS, Memories or Streak endpoints are implemented.
Their OPEN policies remain in the root decision register.

## Local test account

scripts/create_test_account.py provisions test.account@example.com exclusively
through the existing health/register/login/me/logout routes. It generates and
preserves a local password in ignored .local/test-account.json; no tokens are
persisted. An existing conflicting account is never reset. No public seed or
elevation endpoint, API contract change, or schema migration was added.
Authenticated-user access is the highest permission currently implemented.
Administrator capabilities require a separately approved policy.
