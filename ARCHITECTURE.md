# Architecture Blueprint

## Current Club integration

Profile presentation adds local versioned banners in the Club module and consumes
Social's totals through its interface. Bounded local FFmpeg normalization produces
silent H.264/JPEG assets, not a cloud pipeline. Web video uses disposable blob URLs;
native uses a protected fetch followed by an app-cache file. Poster/reduced-motion
and visibility handling are explicit. Wide web uses a left navigation rail and
narrow/native uses bottom navigation, with the same route keys.

Club adds a logically owned meal-journal/preferences module to the existing
monolith; party attendance reuses canonical conversation membership. Food exposes
catalog snapshots and Social exposes photo-event times through module interfaces.
No duplicate auth, score authority or membership truth is introduced. Source uses
schema0016. UI motion has a `.web.tsx` GSAP module and a native Reanimated module;
only the web bundle imports browser/GSAP APIs. Local font/photo assets carry their
licenses and illustrative attribution. Character state lives in the Python Club
module; Three.js/R3F renders one bundled GLB with web/native Canvas adapters.
Frames render on demand while the screen is focused. A bundled static screenshot
keeps Profile and Wardrobe usable if GLB loading or WebGL fails. Existing diagrams below remain conceptual.


## High-level shape

```text
Expo iOS / Android / Web
  ├── REST JSON / OpenAPI (primary)
  └── WebSocket (optional real-time, after REST stable)
                 │
            FastAPI server
  ├── core/  auth helpers, config, DB session, permissions
  ├── modules/auth/        users, sessions, profiles
  ├── modules/food/        canteens, dishes, planner
  ├── modules/social/      posts, audiences, friends, follows, blocks
  └── modules/together/    check-in, streaks, memories
                 │
         SQLite + private media directory
```

One process, logically separate services/modules. No cross-module imports of another feature's internal repository/service unless explicitly agreed. Prefer module-facing interfaces with documented contracts.

## Current monorepo layout

```text
nthubite/
  AGENTS.md
  apps/
    client/                     # Expo app: routes + feature screens
  backend/
    app/
      main.py
      core/                    # auth context, config, database, shared policy
      modules/
        auth/
        food/
        social/
        together/
    migrations/
    tests/
  docs/
    features/
    handoffs/
  templates/                   # Issue / AI task / PR / handoff
  scripts/                     # local tools, scope gate
```

The core implementation exists. The diagram above describes the stack and module
boundaries, not release readiness; WebSocket remains optional here. GitHub CI and
CODEOWNERS are proposed follow-ups, not installed infrastructure. See
[file ownership and proposed feature extraction](docs/FEATURE_OWNERSHIP.md) and
[cleanup audit](docs/REPOSITORY_CLEANUP.md). Root planning documents live at the
repository root; implementation contracts live in `docs/`.

### Ownership boundary

- **Member A — Food:** canteens, menus, dishes, planner algorithm and UI.
- **Member B — Accounts + Social:** local login, profile, posts/media social flows and UI.
- **Member C — Together:** invite/confirmation, GPS fallback, Memories, Streak and UI.
- **Shared core:** jointly owned. A proposed change affecting other features uses Impact-Based Approval. Feature ownership is not permission to alter a shared schema unilaterally.

## Shared data ownership (suggested conceptual entities)

- `users`, `auth_sessions` → Auth/Social module. Store a stable app-level user ID independent of login-provider internal IDs.
- `canteens`, `dishes`, optional `menu_entries` → Food module; consider snapshots for changing prices.
- `posts`, `post_media`, optional `friendships` → Social module.
- `together_sessions`, `session_participants`, `location_verifications`, `streaks`, `streak_events`, `recovery_uses` → Together module.
- `memories`, `memory_contributions`, `media_assets` → Together/Media boundary; final ownership/edit policy **OPEN**.

Relationships should use real foreign keys and explicit deletion policies. Never store another person's password or duplicate `users` in each module. Actual schema must be reviewed before migration.

## API contracts

- HTTP + JSON, FastAPI/Pydantic as authoritative schema, generated OpenAPI.
- TypeScript clients should follow the same OpenAPI. Prefer generated types; versioned contract updates in the same PR as backend behavior changes.
- Each endpoint documents: path/method, input/output schema, auth/permissions, error codes, pagination if needed and tests.
- Propose `POST /api/v1/together/sessions`, `POST /api/v1/together/sessions/{id}/confirm`, `GET /api/v1/planner/recommendations` as **examples only**, not approved endpoint names.
- Treat API contract change as Medium or High impact depending on compatibility.
- WebSocket events require event name, payload, authorization, reconnection/fallback and ordering semantics; polling is fine for MVP.

## Authentication & privacy

Local registration/login with secure password hashing (Argon2id recommended), request authentication and ownership/membership checks enforced by FastAPI. Token/session expiration and revocation must be explicitly implemented, tested, and documented before enabling outside a controlled demo. Do not log credentials/tokens.

## Media handling

Store original image files outside a publicly served static folder. Keep metadata (owner, path/key, size/type, visibility, associated record) in DB. Validate file signature, content type and maximum size; use generated filenames; block `../` path traversal. Serve private memories through an endpoint that checks session membership (or short-lived authorized URL in future). Consider resizing before persistent storage to keep demo small.

## Together & Streak correctness

- A completed Together session requires mutual confirmation; location verification status is recorded as GPS/manual.
- Streak credit is a **server-side, atomic/idempotent** operation, not a client counter; multiple check-ins per day permitted but **at most three credits**, separated by **>=3h** for a pair in Taiwan-local day.
- 72h interval and 48h grace/recovery require a precise event-time and concurrency policy (see `DECISIONS.md` OPEN questions).
- Track immutable credit/recovery events or auditable transaction records; calculate derived counters consistently.
- **Manual fallback must not masquerade as GPS-verified presence.**


### Current account/Together policy boundaries - 2026-10-18

Social's interface owns directed follow/privacy/discovery/restriction policy.
Together's interface adds current conversation membership, group eligibility,
connection promotion/closure and combined streak history. Notifications use
SQL equivalents of current access rules, with explicit correlated subqueries.
No separate friendship truth or second auth implementation exists.

Together now has focused matching, community/chat/Bibi, and meal-plan routers
alongside the preserved legacy GPS/camera session router. They share the same
SQLite session/transaction and streak policy. REST polling is sufficient for
local chat and matching; no Redis, Celery, paid AI, API key or cloud dependency
is introduced. Feature screens reuse the existing client transport, auth state,
UI primitives, private photos and five-tab navigation, adding an authenticated
chat route. See docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md for runtime evidence and limitations.
