# LOCAL-MVP task specification

Source: direct user request, 2026-10-10. Owner: project lead (user).
No GitHub setup required. User authorized new shared foundation; original
documentation is preserved. Human review remains necessary before integration.

## Journeys and acceptance

- Register with email/name/password; login, view/edit own profile, logout.
  Stable UUID users, Argon2id hashes, random revocable eight-hour sessions.
  Extra identity fields rejected; authorization always derives from bearer token.
- Discover: DB canteens/dishes/TWD prices; text/canteen/diet/price filters,
  bounded pagination, loading/empty/error/retry UI.
- Planner: total whole-TWD budget 1..3000, 1..3 distinct meals, diet and
  preference tags. Server selects matching available dishes; explicit no-match.
  No fabricated nutrition claims; client prices are not inputs.
- Shared five tabs with accessible reusable components; no expensive motion.
- REST connections to the local server. SQLite persists on server laptop.
  Local-first means LAN server with SQLite; offline writes/sync are not specified.
- Social, Together, Memories and Streak implementation require OPEN policies.
  Never manufacture acceptance evidence for them.
- Food data: no real campus dataset supplied; no actual NTHU venue/menu claims.
  Synthetic seed remains opt-in and pending approval.

## Validation and security

Password 10..128 characters; name 1..60 after whitespace trimming, bio <=240.
Email normalized; reject duplicates. Session expiry/revocation checked per request.
Auth endpoint rate limiting: 10 attempts/IP/minute in one local process;
not a distributed production control. UTC epoch timestamps.
Native token persistence uses SecureStore; browser session is memory-only.

## Changes and dependencies

New auth/food schemas and /api/v1 contracts; Alembic initialization only.
No preexisting implementation or migration. New UI/nav/build configuration
within directly assigned scope. SQLAlchemy, Alembic, Argon2, Pydantic,
Expo Router/SecureStore recommended defaults minimize unnecessary libraries.

## Tests

See docs/checkpoints.json. Python planner boundary/oracle tests; auth/API
authorization/error tests; migration upgrade/downgrade on disposable DB only;
TypeScript/lint/web export and manual web/phone workflows separately recorded.
>=50% Python coursework definition must be confirmed with TA; do not claim
file counts or source lines satisfy the rubric.
