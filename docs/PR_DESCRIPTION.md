# LOCAL-MVP: local auth, food catalog and budget planner foundation

Direct user assignment; no GitHub issue/repository is required for this session.
Impact: High initial shared auth/schema/config/navigation foundation, explicitly
authorized by the user. Exact UI/data/Social/Together OPEN policies remain pending.

Adds a FastAPI modular monolith with SQLite schema/migrations, server-owned auth
and prices, catalog REST queries, and an exact Python budget planner. Adds Expo
Router account/Discover/Planner/Profile screens and a typed fetch client with
tested session/transport logic. Five tabs are present in source; Social/Together
clearly state unavailable. Catalog remains empty until verified records are supplied.

Validation: see docs/PROGRESS.md and individual checkpoint journals for executed
checks. Standard-library SQLite/planner/rate-limit/recovery tests and Node client
behavior tests run locally. FastAPI/API/Alembic wrapper tests, Ruff, strict TS,
ESLint and Expo export initially could not run. Client dependencies were later
installed by the user: strict TS, ESLint, web export and 31 Node tests now pass
in AUTH-FIX-01. Backend tests/Ruff, live API authentication and manual UI remain
blocked/unverified because Python packages are absent in the restricted environment.

Shared additions: users/auth_sessions/canteens/dishes schema revision 0001,
new /api/v1 contracts, guarded five-tab routes, reusable neutral UI primitives.
Original planning documents are preserved. No production data is removed.
No photo/GPS/social/streak schema or policy is invented.

Review follow-up: install dependencies and commit lockfile; run all pending gates,
inspect OpenAPI/TS parity, approve palette/icons/data policy, manually check web
and phone, confirm coursework Python grading rules with TA. Different-member
review required before a future merge. No merge/deployment/Issue-Done action taken.

Run commands: docs/RUNNING.md. Recovery: docs/RESUME.md.

The web-access follow-up fixes silent disabled submission and generic validation
errors, reports unavailable backend service, and adds a PowerShell startup command
for both services. A Python developer tool creates/reuses a generated test account
through the existing API without changing permissions, resetting accounts or
persisting tokens. Eleven local HTTP provisioning tests and three Windows
preflight tests pass; full launcher startup and real account creation remain
unverified until FastAPI packages are installed. No API/schema change was made.
