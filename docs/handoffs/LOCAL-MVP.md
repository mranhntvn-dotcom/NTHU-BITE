# LOCAL-MVP Handoff - checkpointed local MVP foundation

**Owner:** Project lead (user)  
**AI agent:** Codex  
**Branch / PR / Issue:** Direct user assignment; no Git repository or GitHub setup  
**Date:** 2026-10-10 (Asia/Taipei)  
**Status:** Partial implementation checkpointed; full runtime verification blocked; not merged

## Summary

Source exists for FastAPI local auth/profile, food catalog REST, Python planner,
SQLite/SQLAlchemy models and Alembic v0001, plus Expo account/food/planner/profile
screens and five guarded tabs. Auth/API/Expo behavior is NOT claimed verified.
SQLite persistence, relational constraints, catalog import, planner, rate limiter,
checkpoint recovery, and client transport/session behavior have passing local tests.

An empty backend/data/bite.db was explicitly initialized using the shared v0001 DDL.
No real or demo food seed was enabled. No real credentials were created.
Synthetic fixtures exist only in disposable tests.
Social/Together tabs are explicitly unavailable, pending product policy.

## Changed files

- backend/app/core: configuration, database/permissions/session helpers, errors and limiter.
- backend/app/modules/auth: user/session models, schemas, register/login/logout/me routes.
- backend/app/modules/food: models/schemas, queries/router, planner and insert-only importer.
- backend/app/main.py: REST application, local CORS, schema/startup check and health.
- backend/migrations, backend/alembic.ini: single v0001 DDL and Alembic wrapper,
  dependency-free explicit empty-database bootstrap.
- backend/tests: schema/planner/import/limiter unit tests and unrun auth/food/API/migration tests.
- apps/client/src: typed fetch client, tested session manager, SecureStore/React binding,
  neutral shared primitives and loading/error request cleanup.
- apps/client/app: login, guarded five tabs, Discover/Planner/Profile source screens.
- apps/client/tests: Node transport/session/amount tests.
- scripts: checkpoint runner/recovery tests, local verification/database check,
  pending full startup smoke and OpenAPI export.
- docs: progress, checkpoints/journals/handoffs, contracts, run/recovery/data/approval/UI docs.
- .gitignore, .python-version, .nvmrc: local artifact exclusions and environment versions.

Original root planning documentation is preserved.

## API / schema / shared-contract impact

High initial foundation within the user's explicitly assigned scope.
Schema revision 0001 adds users/auth_sessions/canteens/dishes with real foreign keys.
Auth uses Argon2id source and opaque expiring/revocable session source.
Food prices are server-owned whole TWD; planner never accepts submitted dish prices.
See docs/API.md, docs/SCHEMA.md and docs/APPROVALS.md.
No social/media/location/memory/streak schema or public media serving was invented.
Human review remains required before a future merge.

## Actual tests and results

Latest consolidated journal: docs/checkpoints/CP-06A.json.

- python scripts/verify_local.py: PASS, 42 Python unit tests and 26 Node tests.
- Python suites: recovery 7, schema 8, limiter 4, planner 12, import/bootstrap 11.
- Node suites: API 13 (including actual localhost HTTP), session 11, amount input 2.
- Python compileall, Node syntax checks of .ts source and client JSON parsing: PASS.
  Node syntax checks are NOT TypeScript typechecking and do not cover .tsx.
- python scripts/database_check.py: PASS; persisted v0001, integrity and foreign keys;
  users/auth_sessions/canteens/dishes each have zero records.
- Full pytest/API/Alembic wrapper tests: NOT EXECUTED; venv has no pytest/dependencies.
- Ruff check/format: NOT EXECUTED; tool absent.
- npm typecheck/lint/export: BLOCKED; tsc/eslint/expo absent.
- Startup smoke: BLOCKED by missing FastAPI/uvicorn/SQLAlchemy/Argon2/settings/validator.
- OpenAPI export: BLOCKED; no generated contract was fabricated.
- Manual UI/web/phone: NOT RUN.

Every checkpoint has its own handoff and actual command journal; failed attempts
are preserved, including a fixed Windows SQLite connection-cleanup bug.

## Known problems / incomplete criteria

- Dependency network access denied with errno 13 / WinError 10013 for npm and PyPI.
  Workspace npm cache writes logs successfully; retrying downloads will not solve
  network permission denial. No additional unchanged install retries are authorized
  as a useful next step until the environment changes.
- npm package-lock and a transitive Python lock remain absent.
- Strict TS/ESLint/Expo and FastAPI integration may reveal additional fixes;
  passing dependency-free logic tests does not prove application startup.
- Premium hex palette/icons not approved; screens use platform defaults.
- No verified food data supplied; importer cannot certify factual accuracy.
- Social/Together/Memories/Streak functionality remains unimplemented.
- Python coursework grading definition still requires TA confirmation.

## Integration notes and exact next steps

1. Read docs/PROGRESS.md, docs/RESUME.md and docs/DEPENDENCIES.md first.
2. In a terminal with package/network access, run the install commands in docs/RUNNING.md.
   Do not remove existing code/database/environments. Preserve and commit successful
   npm package-lock later; inspect Expo's SDK55 dependency check before starting.
3. Run pending CP-01, CP-03, CP-04, CP-05 and CP-06 checks; fix actual failures.
4. Run startup_smoke.py and export_openapi.py with the backend venv Python.
   Inspect generated OpenAPI/client parity and recorded safe error schemas.
5. Run manual browser/phone checklist; record observations, not guesses.
6. Obtain owner palette/data/Social/Together decisions before their related extensions.
7. Keep saving a small checkpoint after each task; human review precedes any future merge.

## Security/privacy notes

No secrets/cloud dependency/deployment/merge. Argon2 hashing and bearer protection
remain runtime-unverified. Rate limiter is single-process local-demo protection,
not distributed authentication infrastructure. Native tokens use SecureStore source;
browser session is memory-only. Offline logout failure preserves the session for
server revocation retry. Local HTTP requires synthetic/demo credentials per the
original security document. No private images or precise location data are stored.
