# NTHU BITE progress

Generated from docs/checkpoints.json. Read docs/RESUME.md before resuming.
Original root planning documents remain authoritative and unchanged.

Task: LOCAL-MVP. User explicitly assigned local MVP and checkpoint work; no GitHub setup or merge required.

## Checkpoint status

| ID | Task | Status | Evidence / next action |
| --- | --- | --- | --- |
| CP-00 | Durable checkpoints and recovery | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-01A | SQLite migration DDL and relational constraints | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-01 | Backend infrastructure, migration and auth | unverified | Checks failed or could not run. Read checkpoint journal before retry. |
| CP-01B | Authentication rate-limit correctness | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-02 | Pure Python budget recommendation algorithm | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-03 | Food catalog and planner REST API | unverified | Checks failed or could not run. Read checkpoint journal before retry. |
| CP-03A | Explicit SQLite bootstrap and atomic supplied-data import | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-04A | Typed API transport behavior | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-04B | Client session lifecycle | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-04 | Expo client foundation and real API requests | unverified | Checks failed or could not run. Read checkpoint journal before retry. |
| CP-05 | Discover, Planner, Profile and five-tab UI | unverified | Checks failed or could not run. Read checkpoint journal before retry. |
| CP-06A | Consolidated offline verification and saved database | verified | 56 Python and 31 Node tests, syntax/JSON and read-only SQLite checks passed. Full FastAPI/manual UI remain unverified. |
| CP-06 | Integration, startup and delivery evidence | unverified | Checks failed or could not run. Read checkpoint journal before retry. |
| AUTH-FIX-01 | Actionable web sign-in and registration errors | verified | Listed automated checks passed; manual UI/review remains separate. |
| AUTH-FIX-02 | Local startup and real-API test-account provisioning | verified | Listed provisioning HTTP, Windows preflight and parser checks passed. Full startup and actual account creation remain AUTH-FIX-03, blocked by backend packages. |
| AUTH-FIX-03 | Live backend registration and seeded-account verification | unverified | Checks failed or could not run. Read checkpoint journal before retry. |

## Completed tasks

- CP-00: Progress generator, atomic journals, recovery guide and tests.
- CP-01A: Authoritative v1 SQLite schema shared with Alembic and executable standard-library constraint tests.
- CP-01B: Bounded per-client rolling-window limiter and concurrency tests.
- CP-02: Deterministic, distinct affordable meals with hard diet filters and explicit no-match.
- CP-03A: Dependency-free persistent SQLite v0001 initialization and validated insert-only catalog imports with provenance.
- CP-04A: Fetch-based typed client with auth, query encoding, validation envelopes, expiry callbacks, cancellation and timeouts.
- CP-04B: Tested token-only persistence, restore/retry, revocation, expiry, stale responses and storage failures.
- CP-06A: Run all locally executable behavioral tests, Python/TS syntax checks, JSON checks and read-only persisted database integrity smoke.
- AUTH-FIX-01: Expose backend availability and field validation without changing auth policy. Verify client types, lint, web build and Node tests.
- AUTH-FIX-02: One PowerShell launcher for backend/client and a reusable test account created through existing API, with generated local credentials.

## Source written but runtime unverified

- CP-01: FastAPI entry point, Argon2id auth/session/profile source, Alembic wrapper and auth/API tests written; Python compileall passed. Dependencies are unavailable; API behavior is unverified.
- CP-03: Catalog query/router/Pydantic schemas and API tests written; compileall passed. Runtime/API integration remains unverified because dependencies are unavailable.
- CP-04: Expo SDK55 dependencies and package-lock now installed by user. Strict TypeScript, lint and web export passed in AUTH-FIX-01. Live API/Expo authentication remains unverified.
- CP-05: Functional neutral account/Discover/Planner/Profile screens, shared accessible primitives, guarded five tabs and request cleanup written. Social/Together explicitly unavailable. Premium palette/icons await approval; Expo runtime and UI checks blocked.
- CP-06: Windows run/recovery/data/API/schema documentation, startup smoke/export scripts and prepared PR description written. Full API/Expo integration cannot be verified without dependencies.
- AUTH-FIX-03: Live FastAPI tests and account-aware smoke are written. Executed checks failed safely due to missing backend packages. Actual account tool also could not reach FastAPI; no real account or credentials file was created.

## Remaining tasks and exact next steps

- CP-01: FastAPI entry point, migration, registration/login/logout, profile and authorization tests.
  Files: backend/app/core, backend/app/modules/auth, backend/migrations, backend/tests/test_auth.py.
  Start: python scripts/checkpoint.py start CP-01
  Verify and save: python scripts/checkpoint.py finish CP-01
  Next: Install requirements only after network permissions change; rerun CP-01. SQLite DDL is independently verified in CP-01A.
- CP-03: DB-backed canteens/dishes, search/diet/price filters, pagination, planner endpoint and tests.
  Files: backend/app/modules/food, backend/tests/test_food.py, docs/API.md.
  Start: python scripts/checkpoint.py start CP-03
  Verify and save: python scripts/checkpoint.py finish CP-03
  Next: After package access is restored, run the existing food API tests and startup smoke against written routes. Keep real catalog empty until verified data or demo approval.
- CP-04: Expo Router, typed API, authentication provider and secure native session persistence.
  Files: apps/client/package.json, apps/client/src, apps/client/app.
  Start: python scripts/checkpoint.py start CP-04
  Verify and save: python scripts/checkpoint.py finish CP-04
  Next: Client dependencies and package-lock now exist. See AUTH-FIX-01 for passing strict typecheck/lint/web export. Real browser authentication remains blocked by backend packages; manual UI still required.
- CP-05: Shared UI, loading/empty/error states, account forms, food filters and budget planner.
  Files: apps/client/app, apps/client/src/components, apps/client/src/hooks, docs/UI_STATUS.md.
  Start: python scripts/checkpoint.py start CP-05
  Verify and save: python scripts/checkpoint.py finish CP-05
  Next: Client dependencies and package-lock now exist. See AUTH-FIX-01 for passing strict typecheck/lint/web export. Real browser authentication remains blocked by backend packages; manual UI still required.
- CP-06: Full API test suite, lint, Windows commands, startup smoke, generated OpenAPI and review notes.
  Files: docs/RUNNING.md, docs/PR_DESCRIPTION.md, docs/handoffs, scripts.
  Start: python scripts/checkpoint.py start CP-06
  Verify and save: python scripts/checkpoint.py finish CP-06
  Next: Run scripts/run-local.ps1 -Setup in internet-enabled normal PowerShell, then rerun blocked backend gates and startup smoke. Account file is generated locally through API; record manual browser checks.
- AUTH-FIX-03: Execute real FastAPI API tests and startup smoke, including test-account creation and reuse.
  Files: scripts/startup_smoke.py, docs/handoffs/AUTH-FIX-03.md.
  Start: python scripts/checkpoint.py start AUTH-FIX-03
  Verify and save: python scripts/checkpoint.py finish AUTH-FIX-03
  Next: Backend packages must be installed by an internet-enabled normal PowerShell. Manual browser sign-in remains separate.

## Current blockers

- Dependency download is denied by sandbox network permissions: WinError 10013 for npm and PyPI. Do not retry unchanged install commands.
- Owner decisions pending: exact UI palette/icons, verified food dataset or opt-in synthetic demo, Social/Together policies.
- Current auth diagnosis: Expo installed and port 8081 reachable; backend packages fastapi/uvicorn/sqlalchemy/argon2 absent and port 8000 does not respond. Backend downloads still denied by WinError 10013.
- FastAPI/API/Alembic and actual test-account creation require missing backend packages. Frontend typecheck/lint/web export passed; manual authentication and live API remain unverified.

## Decision state

- Selected stack and five tabs are approved in root DECISIONS.md and the user's request.
- UI hex palette remains a proposal until approved.
- No NTHU food data has been supplied; do not present synthetic records as actual NTHU facts.
- Social/Together lifecycle, feed, GPS, memories and recovery rules remain OPEN.

## Always follow

- Preserve all original root documentation.
- Keep source-written and runtime-verified claims distinct.
- No deployment, merge, destructive actions or fabricated campus data.
- Do not retry unchanged dependency downloads until sandbox/network permissions change.
- A verified checkpoint means its listed automated checks passed; it does not imply
  human UI testing, approval, installation, or startup not covered by those checks.
- See docs/checkpoints/<ID>.json for actual command results and interruption state.
- Review docs/handoffs/<ID>.md and docs/PR_DESCRIPTION.md before integration.
