# RUN-APP handoff

## Club refinement running — 2026-11-08

Restarted only the verified previous Expo process for this checkout. Web remains
http://localhost:8081, now with source watching enabled, supported Node24.20.0,
local Club fonts and production GSAP. Backend remains the existing preview API
on8000; original DB/media are untouched. The running preview is still
`.local/club-preview-20261107T194828Z/`, schema0014, test confirmation mode.
Live Chromium check passed: sign-in rendered, local display font loaded, API ready,
zero page errors. Screenshot `.cache/club-refinement/live-signin.png`.
See the [refinement handoff](SHARED-CLUB-REFINEMENT.md) for implementation/cleanup
and test results. Recorded older Expo session/process IDs below are historical.


## Current Club preview startup — 2026-11-08

Direct assignment: start the project so the user can view it. Both ports were
free. Started FastAPI at http://localhost:8000 and Expo web at
http://localhost:8081; opened the app with the system browser.

The original database is schema0012. To preserve it, created a SQLite online
backup and copied private media to ignored
`.local/club-preview-20261107T194828Z/`. Only this preview copy was upgraded to0014;
its integrity and foreign keys passed. The original database/media and environment
files were unchanged. Edits made through this running app persist in the preview
copy, not the original database. Bibi uses local parsing for this preview.

Runtime: `/tmp/bite-club-resume-py/bin/python` and Node24.20.0 at
`/tmp/node-v24.20.0-linux-x64/bin`. Backend exec session14293 (PID78389), Expo
session84480. Paths/settings were supplied only to those processes. Do not
blindly kill these recorded IDs later; verify current ownership first.

Actual verification: health200, statusok/schema0014/test confirmation;
web HTTP200; localhost8081 CORS preflight200; headless Chromium renders the live
sign-in form with API available and no page errors. Screenshot:
`.cache/club-implementation/live-startup.png`. The visible browser open command
returned0. Full unit/type/lint/build suites were not rerun for this startup-only
task; no maintained application source or dependency version was changed.
Expo reports available patch versions and a nonfatal DevTools download fallback;
normal live web rendering passed without upgrading dependencies. Expo is in CI
mode for unattended startup, so automatic source reload is disabled.

Prepared PR note: record isolated Club preview startup and actual live HTTP/browser
verification. No commit, push, PR submission, merge or deployment was performed.
Earlier run reports below are historical.


## Stopped at user request — 2026-10-29

The user requested `./stop`. Verified exact executable arguments and this clone's
working directories, then sent SIGTERM only to the task's backend (PID 88280) and
Expo (PID 90623). Both localhost ports 8000/8081 were confirmed closed. Preserved
database revision 0012, its private backup, media, dependencies and source edits.
No application test suite was rerun for this operational stop.

## Local startup and schema 0012 — 2026-10-29

Direct user request: start the project after the approved Together replacement.
This startup request authorizes the normal local backup/migration needed to run
that source against this clone's existing database. Preserve all accounts/media
and unrelated dirty source; no reset, reseed, push, merge or deployment.

Both localhost ports were verified free before startup. The existing database was
0011 with a clean integrity/foreign-key check. Ran the existing migration helper
from backend using /tmp/nthu-bite-swipe-py313/bin/python -B
../scripts/migrate_local.py. It created the ignored private pre-upgrade backup
.local/backups/bite-before-0012-20261029T134353Z-e4514720.db, upgraded to 0012 and
verified all original rows/columns, foreign keys and integrity. No account or
media reset and no discovery consent or Like was inferred.

Start the backend with /tmp/nthu-bite-swipe-py313/bin/python -B -m uvicorn
app.main:app --host 127.0.0.1 --port 8000 from backend (PID 88280 at startup;
verify current command/cwd before stopping it). Start Expo with the existing
Node 24.20.0 in /tmp and existing project dependencies from apps/client, using
EXPO_OFFLINE=1 BROWSER=none CI=0 and expo start --web --localhost --port 8081
--clear. Expo watch mode is active. These temporary runtime paths may disappear
after a reboot; normal fresh-environment setup remains documented separately.

The first live development bundle exposed missing lightningcss-linux-x64-gnu
1.33.0 in the existing node_modules, although the same version is already locked.
Downloaded only that official optional package, verified its package-lock SRI
checksum and identity/version, then installed it into the ignored node_modules.
package.json, package-lock.json and all app configuration are unchanged. A native
CSS transformation passed. Restarted only the verified task-created Expo process
(PID 88391), leaving the backend running. Earlier browser readiness attempts
failed on the missing native binary; their timeouts are not passed checks.

Actual startup verification:

- Backend GET /api/v1/health: 200, ok, schema 0012, existing confirmation mode test.
- Expo GET /status: 200, packager-status:running; app HTML: 200.
- Actual CORS preflight permits http://localhost:8081.
- Served OpenAPI contains discovery, candidates, swipes and matches routes.
- scripts/database_check.py: passed persisted revision, integrity and foreign keys.
- Final real-HTTP Chromium login-render evidence is recorded in
  .cache/run/startup-0012.json and startup-0012.png; no account credentials are used.
  Username/Sign in rendered, API readiness succeeded and there were zero page errors.
- Startup evidence/backup presence and handoff whitespace checks passed. The
  Together scope gate still fails on the pre-existing mixed-owner branch/workspace;
  its current output is .cache/run/startup-scope.txt. No ownership/base exemptions.
- Python/API unit suites, TypeScript/lint and native-device QA were not rerun for
  this operational startup. The previous implementation handoff has its own results.

The application URL is http://localhost:8081; backend docs are
http://127.0.0.1:8000/docs. Both services bind to loopback. No visible browser was
opened automatically. The dependency validation/DevTools download warning in
Expo offline mode is nonfatal and does not imply a cloud runtime dependency.

Prepared PR note: document local startup, backed-up 0011-to-0012 rollout and repair
of the already locked Linux CSS optional dependency. No maintained runtime source,
API contract or dependency version changed in this startup task.

## Stopped at user request - 2026-10-18

Stopped the verified project backend, Expo/Metro and matching-demo queue helper.
Each PID was checked against its expected command before stopping; the Expo log
identified this clone's client directory. No matching runtime processes remained,
and connection probes to ports 8000/8081 could no longer connect. Saved accounts,
database, media and source were preserved. No browser windows were closed.

## Latest run check - 2026-10-18

Direct user request: start the app. The existing backend and Expo services are
already healthy and were retained. GET `/api/v1/health` returned ok, schema 0011,
confirmation mode test; Expo `/status` returned `packager-status:running`.
The application address is http://localhost:8081. No source, configuration,
account, database or media changes; no dependency installation or migration.

Automatic opening of the visible browser was rejected by the environment's
command policy. The user can open the local address directly. Browser rendering
verification timed out after 45 seconds in headless Edge. Separate HTTP requests
to both localhost:8081 and 127.0.0.1:8081 returned 200 with the application HTML;
rendered login is therefore not claimed by this check. No full test suite
or native-device testing was run for this startup-only request.

The October 10 missing-dependency diagnosis below is historical and superseded.

## Historical attempt - 2026-10-10

Date: 2026-10-10. Direct user request: run the app. Status: blocked.

Backend startup smoke executed and exited 1: missing fastapi, uvicorn, sqlalchemy, argon2, pydantic_settings and email_validator. Client start executed with npm.cmd start -- --web --offline and exited 1: expo executable unavailable. Neither application server started. No successful startup or UI test is claimed.

Dependency checks and registry/PyPI TCP probes confirmed missing packages and PermissionError errno 13 / WinError 10013. No repeated installation was attempted. Existing source, database and original planning documentation preserved.

Evidence: docs/checkpoints/run-app-attempt.json. Next: follow exact first-time install and two-terminal startup commands in docs/RUNNING.md from an internet-enabled PowerShell. After installation run blocked checkpoints and startup smoke, fixing actual failures before claiming completion.
