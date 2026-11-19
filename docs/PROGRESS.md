# NTHU BITE progress

> Historical/checkpoint material below may describe older source or environments.
> Current setup: [RUNNING.md](RUNNING.md). Current implementation and acceptance:
> [documentation map](README.md#current-work-and-acceptance). Do not treat older
> schema versions, test counts or missing-dependency diagnoses as current facts.

**AUTH-USERNAME — 2026-10-11:** New registration/login forms require only username
and password. Existing accounts retain their identifiers/passwords/IDs and can
use their old email as username. No DDL or original saved-data migration is part
of this task. See [task handoff](handoffs/AUTH-USERNAME.md) for actual checks and
local snapshot runtime details. Integration/device acceptance remains separate.

**Saved integration checkpoint — 2026-10-11:** See
[project status and unfinished items](archive/reports/PROJECT_STATUS_2026-10-11.md).
Approved Lead Auth correction, isolated Food QA and final Social/Auth browser
checks pass. Combined demo candidate, persistent0004→0005 upgrade, full Food M2A,
native/device QA and imagery/nutrition/saved-day decisions remain pending.
Historical generated checkpoint rows below are preserved; this update does not
mark them verified or claim demo readiness.

Generated from docs/checkpoints.json. Read docs/RESUME.md before resuming.
Root planning documents remain authoritative; dated user approvals may update them.

Task: FRIENDS-SOCIAL. Direct leader approvals: reciprocal code/QR Friend with acceptance/unfriend/block; independent one-way Follow; Private/Friends/Community, Community = BITE sign-ins without NTHU verification; Together/Shared Memories require current Friend. Preserve prior work; no deployment/push/merge.

## Checkpoint status

| ID | Task | Status | Evidence / next action |
| --- | --- | --- | --- |
| CP-00 | Durable checkpoints and recovery | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-01A | SQLite migration DDL and relational constraints | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-01 | Backend infrastructure, migration and auth | unverified | Historical failed gate; newer implementation/evidence is in MVP-COMPLETION. |
| CP-01B | Authentication rate-limit correctness | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-02 | Pure Python budget recommendation algorithm | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-03 | Food catalog and planner REST API | unverified | Historical failed gate; newer implementation/evidence is in MVP-COMPLETION. |
| CP-03A | Explicit SQLite bootstrap and atomic supplied-data import | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-04A | Typed API transport behavior | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-04B | Client session lifecycle | verified | Listed automated checks passed; manual UI/review remains separate. |
| CP-04 | Expo client foundation and real API requests | unverified | Historical failed gate; newer implementation/evidence is in MVP-COMPLETION. |
| CP-05 | Discover, Planner, Profile and five-tab UI | unverified | Historical failed gate; newer implementation/evidence is in MVP-COMPLETION. |
| CP-06A | Consolidated offline verification and saved database | verified | 56 Python and 31 Node tests, syntax/JSON and read-only SQLite checks passed. Full FastAPI/manual UI remain unverified. |
| CP-06 | Integration, startup and delivery evidence | unverified | Historical failed gate; newer implementation/evidence is in MVP-COMPLETION. |
| AUTH-FIX-01 | Actionable web sign-in and registration errors | verified | Listed automated checks passed; manual UI/review remains separate. |
| AUTH-FIX-02 | Local startup and real-API test-account provisioning | verified | Listed provisioning HTTP, Windows preflight and parser checks passed. Full startup and actual account creation remain AUTH-FIX-03, blocked by backend packages. |
| AUTH-FIX-03 | Live backend registration and seeded-account verification | unverified | Historical failed gate; newer implementation/evidence is in MVP-COMPLETION. |
| MVP-COMPLETION | Integrated private Social, Together, Memories and UI | verified | 11 gates passed: 107 Python, 34 Node, 20 script tests/1 skip; types/lint/build/HTTP/DB/OpenAPI. Browser/device tracked separately. |
| MVP-WEB | Expanded rendered web workflows | unverified | Unverified: latest browser auth/health requests denied by sandbox; prior core workflows passed. Failure journals retained. |
| UI-REFRESH | apple-design frontend, avatar and daily nutrition refresh | in_progress | 113 Python, 37 Node, 20 script tests/1 skip; type/lint/build/HTTP/DB and one-account web passed. Full daily nutrition/plans await product decisions. |
| UI-INSTAGRAM | Remove green and adopt Instagram-style frontend | verified | 37 Node tests, types/lint, clean normal/test exports and single-account Edge 320/390/1280 passed. Full multi-account/device/human acceptance remains separate; earlier nutrition/plan work stays incomplete. |
| FRIENDS-SOCIAL | Reciprocal Friend, one-way Follow and opt-in Social audiences | unverified | API/build gates passed. Live0004 backend could not be stopped; new rendered flow denied JS. See docs/checkpoints/FRIENDS-SOCIAL.json for actual results. |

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
- MVP-COMPLETION: Complete approved backend/client slice and verify migration/privacy/concurrency/streak, HTTP, types/lint/build. Rendered web evidence is tracked separately in MVP-WEB.
- UI-INSTAGRAM: Monochrome shared UI, Social feed, Explore grid, Profile own photos, Memories grid and responsive sidebar/bottom navigation.

## Source written but runtime unverified

- CP-01: Historical source state superseded by the integrated MVP-COMPLETION implementation.
- CP-03: Historical source state superseded by the integrated MVP-COMPLETION implementation.
- CP-04: Historical source state superseded by the integrated MVP-COMPLETION implementation.
- CP-05: Historical source state superseded by the integrated MVP-COMPLETION implementation.
- CP-06: Historical source state superseded by the integrated MVP-COMPLETION implementation.
- AUTH-FIX-03: Historical source state superseded by the integrated MVP-COMPLETION implementation.
- MVP-WEB: Core rendered workflow run passed; expanded workflows later completed but uncaught font-download failures were diagnosed. BiteIcon now catches font errors and provides accessible labeled navigation fallback. Latest full rerun has no uncaught page errors before sandbox denied a second registration; remains unverified.
- UI-REFRESH: True
- FRIENDS-SOCIAL: API and UI source implemented;121 Python/39 Node, types/lint/Ruff/exports and13 script tests passed,1 skipped. New UI browser/device and saved-DB upgrade not verified.

## Remaining tasks and exact next steps

- CP-01: FastAPI entry point, migration, registration/login/logout, profile and authorization tests.
  Files: backend/app/core, backend/app/modules/auth, backend/migrations, backend/tests/test_auth.py.
  Start: python scripts/checkpoint.py start CP-01
  Verify and save: python scripts/checkpoint.py finish CP-01
  Next: Read MVP-COMPLETION checkpoint and handoff; do not repeat obsolete missing-package diagnoses.
- CP-03: DB-backed canteens/dishes, search/diet/price filters, pagination, planner endpoint and tests.
  Files: backend/app/modules/food, backend/tests/test_food.py, docs/API.md.
  Start: python scripts/checkpoint.py start CP-03
  Verify and save: python scripts/checkpoint.py finish CP-03
  Next: Read MVP-COMPLETION checkpoint and handoff; do not repeat obsolete missing-package diagnoses.
- CP-04: Expo Router, typed API, authentication provider and secure native session persistence.
  Files: apps/client/package.json, apps/client/src, apps/client/app.
  Start: python scripts/checkpoint.py start CP-04
  Verify and save: python scripts/checkpoint.py finish CP-04
  Next: Read MVP-COMPLETION checkpoint and handoff; do not repeat obsolete missing-package diagnoses.
- CP-05: Shared UI, loading/empty/error states, account forms, food filters and budget planner.
  Files: apps/client/app, apps/client/src/components, apps/client/src/hooks, docs/UI_STATUS.md.
  Start: python scripts/checkpoint.py start CP-05
  Verify and save: python scripts/checkpoint.py finish CP-05
  Next: Read MVP-COMPLETION checkpoint and handoff; do not repeat obsolete missing-package diagnoses.
- CP-06: Full API test suite, lint, Windows commands, startup smoke, generated OpenAPI and review notes.
  Files: docs/RUNNING.md, docs/PR_DESCRIPTION.md, docs/handoffs, scripts.
  Start: python scripts/checkpoint.py start CP-06
  Verify and save: python scripts/checkpoint.py finish CP-06
  Next: Read MVP-COMPLETION checkpoint and handoff; do not repeat obsolete missing-package diagnoses.
- AUTH-FIX-03: Execute real FastAPI API tests and startup smoke, including test-account creation and reuse.
  Files: scripts/startup_smoke.py, docs/handoffs/AUTH-FIX-03.md.
  Start: python scripts/checkpoint.py start AUTH-FIX-03
  Verify and save: python scripts/checkpoint.py finish AUTH-FIX-03
  Next: Read MVP-COMPLETION checkpoint and handoff; do not repeat obsolete missing-package diagnoses.
- MVP-WEB: Edge against real disposable FastAPI/SQLite: three accounts, auth/food/planner/posts/GPS/manual/streak/memories/profile, retry and 320/390/1280 widths.
  Files: apps/client/e2e/workflows.mjs, apps/client/e2e/export-test.mjs, scripts/web_smoke.py.
  Start: python scripts/checkpoint.py start MVP-WEB
  Verify and save: python scripts/checkpoint.py finish MVP-WEB
  Next: Rerun this gate in a normal terminal with working local browser/socket access. Inspect screenshots. Device/release checks remain separate.
- UI-REFRESH: White/pastel layouts and own-avatar core delivered; full daily nutrition/plan and partner-reader choices pending.
  Files: apps/client, backend/auth, migration 0004, tests/scripts/docs; see docs/handoffs/UI-REFRESH.md.
  Start: python scripts/checkpoint.py start UI-REFRESH
  Verify and save: python scripts/checkpoint.py finish UI-REFRESH
  Next: Read pending answers, finalize nutrition/retention/partner-reader contracts, implement remaining slice and define complete gates before finish.
- FRIENDS-SOCIAL: Personal code/QR and acceptance, unfriend/block, Follow, Private/Friends/Community, Friend gates for Together and participant albums; product market analysis.
  Files: Social/Together API, migration0005, typed client/screens/ConnectionsPanel, tests, migration launcher and task docs; see handoff.
  Start: python scripts/checkpoint.py start FRIENDS-SOCIAL
  Verify and save: python scripts/checkpoint.py finish FRIENDS-SOCIAL
  Next: Stop confirmed old backend from owning terminal, run launcher for backup/preservation/0005, then browser/phone review. Earlier nutrition/plan/moderation choices remain separate.

## Current blockers

- Physical iOS/Android, native GPS and release performance require device verification.
- Coursework Python metric requires TA confirmation.
- Expanded MVP-WEB gate remains unverified: sandbox intermittently denies JS/font/API requests with ERR_NETWORK_ACCESS_DENIED. Native/device/release checks remain separate.
- Avatar partner readers remain an unanswered product choice; own-avatar core is implemented.
- Nutrition/local DEMO imagery policy and private daily-plan retention are unanswered; daily nutrition/persistence is not implemented.
- FRIENDS-SOCIAL source/API checks passed; new rendered UI remains unverified because localhost JS was denied even after escalation.
- Verified live port8000 backend/saved DB remain0004; Windows denied stopping old Python PID13592. Stop the confirmed current process from its owning terminal then run launcher for backup/upgrade0005.
- Public moderation/reporting/anti-spam, distribution and stable hosting remain incomplete; shared memory editing/deletion remains OPEN.
- Locket widget/photo push and Food Wrapped are not implemented.

## Decision state

- Root DECISIONS.md 2026-10-10 approvals supersede older pending records: labeled synthetic demo, shared tokens/icons, Together lifecycle/GPS/recovery.
- Historical MVP approval: own-only private Social and participant albums; superseded by latest FRIENDS-SOCIAL audiences and current-friend album access.
- No push, merge, history rewriting or data destruction.
- Latest 2026-10-11 no-green Instagram direction supersedes earlier pastel/appearance requirements; feature and OPEN policies remain applicable.
- Accepted Friend is independent from Follow; mutual follows do not create friendship. Follow reads Community only and grants no meal/album privileges.
- Community requires BITE login and does not verify NTHU membership; old posts remain Private. Unfriend/block revokes album access but retains rows/history.

## Always follow

- Update requirements/contracts within the explicit user assignment; preserve unrelated staged/unstaged work.
- Keep source-written and runtime-verified claims distinct.
- No deployment, merge, destructive actions or fabricated campus data.
- Do not retry unchanged dependency downloads until sandbox/network permissions change.
- A verified checkpoint means its listed automated checks passed; it does not imply
  human UI testing, approval, installation, or startup not covered by those checks.
- See docs/checkpoints/<ID>.json for actual command results and interruption state.
- Review docs/handoffs/<ID>.md and docs/PR_DESCRIPTION.md before integration.
