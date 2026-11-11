# UI-REFRESH implementation contract — 2026-10-11

> **Latest visual override:** The leader rejects green and requests Instagram styling for all tabs. [UI-INSTAGRAM.md](UI-INSTAGRAM.md) supersedes earlier palette/appearance instructions; feature and access requirements remain applicable.

Direct leader assignment: implement the updated requirements; subsequent explicit
instruction selects the apple-design skill for frontend design. Existing branch
and staged/unstaged work are preserved. No push, merge or Issue Done action.

Shared visual changes and additive avatar API/schema are classified **Medium**:
existing routes/tab names/auth/session rules and existing table columns remain
compatible; affected owners must review before integration. These changes are
necessary to the directly requested UI and Profile avatar feature. Wider avatar
visibility remains an OPEN product/security decision and is not enabled here.

## Own-avatar core (common to both pending reader choices)

- New Auth-owned `avatars` table: user FK/primary key, unique random version UUID,
  generated private media key. Existing users/table columns are preserved.
- `Profile.avatar_path` is nullable and returned only on own profile responses.
- `POST /api/v1/auth/me/avatar`: bounded image_base64 only; replace own avatar,
  returning own Profile. Identity is derived from bearer auth; reject extra fields.
- `DELETE /api/v1/auth/me/avatar`: remove own avatar, idempotently return Profile.
- `GET /api/v1/auth/avatars/{version}/image`: current owner's sanitized JPEG;
  missing/stale/unauthorized identifiers return 404; missing auth returns 401.
  Partner reads await the pending decision and its separate access tests.
- Reuse 3 MB body / 2 MB decoded / 16 MP JPEG/PNG validation and local metadata
  stripping; failed replacement retains old DB/media; serialized mutations avoid
  races. Clean up new media on rollback and replaced/deleted media after commit.
- Client: circular preview, cancel/save/replace/remove, initials/error fallback;
  refresh own profile state with generation checks, never a token-bearing URL.
- Forward migration is tested on disposable data before saved DB backup/upgrade.

## Pending slices

The async product questions remain pending: partner avatar reads; source-backed
versus labeled DEMO nutrition/illustrations; daily-plan history/retention.
No nutritional values, source provider, asset rights or persistence rule is
invented while waiting. Current Planner preview shows unknown metrics honestly;
it is explicitly not a saved day or logged intake.

## Frontend direction

Apple-design: platform type, compact headings, calm white surfaces, content-led
grouping, immediate pressed/focus/selected feedback, predictable modal tasks and
no decorative motion. Solid surfaces and static modal transitions retain contrast
and reduced-motion/transparency support without a new runtime dependency.
Requested Instagram/ShopeeFood/MyFitnessPal/Locket/Strava hierarchy remains the
screen direction. Palette values live in existing tokens.ts.

Validation: own-avatar auth/invalid/rollback/replacement/removal/persistence and
concurrency tests; existing suites and migration preservation; client transport/
session tests, typecheck/lint/build and rendered single-account review. Existing
multi-account web denial is recorded separately, never converted to a pass.
