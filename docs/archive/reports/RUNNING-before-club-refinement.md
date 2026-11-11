# Run NTHU BITE on Windows PowerShell

## Current V2 setup — 2026-10-15

Source now requires schema0007. From the repository run
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1`;
open http://localhost:8081. The launcher backs up/migrates an older local SQLite
database and configures the three sourced campus venues from
`docs/data/nthu-venues.json`, without replacing conflicting catalog rows or DEMO
data. Stop an old API first; the launcher never kills an unknown process.

Temporary dorm testing is leader-approved: put `TOGETHER_GPS_ENABLED=false` in
`backend/.env`, then restart the backend. New invitations show a Dorm test label;
each person confirms without location permission and takes one camera photo.
Both confirmations and both photos are still required, and local streak limits
still apply. Test provenance persists on historical meals. Set true and restart
to restore GPS; pending test meals then need cancellation/reinvitation. Existing
GPS meals cannot silently become test meals. Core config defaults true; the
development `.env.example` explicitly opts into false. Native camera/GPS requires
permission; phone web over plain HTTP LAN cannot use camera like localhost can.

Camera/location/manipulator/gesture dependencies and Expo config are updated.
Use `-Setup` only if this clone lacks packages. Native development builds should
be rebuilt for changed plugins. Physical-device verification is still required.

Browser QA defaults to the current V2 workflow, replacing the obsolete default
V1 workflow contract. Run `node e2e/export-test.mjs` from apps/client, then
`backend/.venv/Scripts/python.exe -B scripts/web_smoke.py` from root for real HTTP.
When host networking blocks browser assets, an explicitly distinct in-process
render check is available from apps/client:
`$env:BITE_WEB_TRANSPORT='in-process'; $env:BITE_DORM_TESTING='1'; node e2e/social-v2.mjs`.
It runs the actual compiled UI and FastAPI over stdio with disposable synthetic
DB/media and simulated camera; it does not validate TCP/CORS or real-device GPS.
Regular exports should use the normal local API URL, not the test port8765.

Earlier setup/version/run notes below are historical and superseded here.

## Fresh clone update — 2026-10-14

New teammates should follow [GETTING_STARTED.md](../../GETTING_STARTED.md), cloning
`team/development-baseline` until the team reviews/merges it into main. Current
source and launcher require schema **0006**. Older 0004/0005 saved-DB/PID notes
below describe past runs, not the state of a new clone or this machine now.
The catalog importer now supports 0006; fresh migration + DEMO import and real
HTTP startup were verified for TEAM-PUBLISH-001. Do not apply old PID instructions
or infer that an original saved database was upgraded by this verification.

Python 3.13 and Node 24.20 are the recorded local environment. Backend and client
packages are present. API unit/integration and rendered web evidence are recorded
in VERIFICATION.md; physical-device verification remains separate.

## Start the local application

~~~powershell
Set-Location D:\NTHU-BITE
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1 -CheckOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1
~~~

Open http://localhost:8081. The launcher preserves .env files, migrates SQLite to
0005, starts a hidden loopback API, verifies health/CORS and creates or reuses the
dedicated test account through the existing APIs. Use -NoWeb to prepare only the
backend/account. Use -Setup in an ordinary internet-enabled terminal only if
dependencies are missing; this sandbox still cannot download packages reliably.
ExecutionPolicy is scoped to the child shell, not changed machine-wide.

If an older API occupies port 8000, inspect/stop that process yourself and restart;
the launcher never kills an unknown server. Server logs and its created PID are
reported under .cache/run. No automatic deployment or Git action occurs.

FRIENDS-SOCIAL changes the required revision to 0005. The launcher now reports a
known older BITE server separately from an unknown occupied port. After the old
backend is stopped, scripts/migrate_local.py creates an ignored private SQLite
backup under .local/backups before upgrading, verifies all original columns/rows
and integrity/foreign keys, and keeps existing posts Private. It does not infer
friendships from prior Together sessions. Do not migrate under a still-running
old API or remove the working DB to resolve the mismatch.

During this task port 8000 was verified as NTHU BITE revision 0004, Python PID
13592. Windows denied stopping it even after escalation, so the saved DB remains
0004. In the terminal that launched that backend, stop it with Ctrl+C. If it was
launched hidden, inspect the CURRENT PID with netstat -ano before stopping the
confirmed BITE process in an administrator PowerShell. PIDs can change; never
blindly kill the recorded number. Then run the launcher command above; use
-Setup if qrcode is missing on another machine. Open localhost:8081 after startup.

Registration/login use username and password only. New usernames are 3–30
letters/numbers/dots/underscores and case-insensitive; existing accounts can use
their previous email in the username field, with their original password.
No account/database migration is needed for this login change. Profile display
name starts as username and remains editable.

Test credentials live only in ignored .local/test-account-username.json. View them locally;
do not paste them into docs/PRs. There is no administrator role. The account has
normal authenticated access and all ownership/participant checks apply.
The old `.local/test-account.json` is preserved; it is not overwritten or used
as the new username test-account file.

## Database and explicit synthetic catalog

Saved backend/data/bite.db is now 0004, contains preserved accounts/sessions and
two labeled demo venues/eight dishes. A pre-upgrade backup is in .local/backups.
For another initialized database, run an explicit migration and opt-in import:

~~~powershell
Set-Location D:\NTHU-BITE\backend
& .\.venv\Scripts\python.exe -m alembic upgrade head
& .\.venv\Scripts\python.exe -m app.modules.food.import_catalog ..\docs\data\demo-catalog.json
~~~

The importer is insert-only. Repeating an import with occupied IDs fails atomically;
never delete or overwrite verified data to reseed. Every demo venue/dish name starts
with [DEMO], is_demo is true, and provenance states that records are synthetic.

## Automated checks

Use `npm.cmd run export:web -- --clear` for the normal web bundle, especially
after `node e2e/export-test.mjs`. Expo's transform cache was observed reusing
the test API URL despite a different environment. The test exporter now uses
--clear; normal export also needs it when switching environments. Never publish
the test bundle at artifacts/web or treat its 8765 API URL as the normal server.

~~~powershell
Set-Location D:\NTHU-BITE\backend
& .\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
& .\.venv\Scripts\python.exe -m ruff check app migrations tests
Set-Location D:\NTHU-BITE
& .\backend\.venv\Scripts\python.exe scripts\startup_smoke.py
& .\backend\.venv\Scripts\python.exe scripts\database_check.py
& .\backend\.venv\Scripts\python.exe -m unittest discover -s scripts -p 'test_*.py'
& .\backend\.venv\Scripts\python.exe scripts\export_openapi.py
Set-Location apps\client
npm.cmd test
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run export:web
~~~

The HTTP startup smoke and API tests use disposable databases. The saved-database
check is read-only. The generated docs/openapi.json is exported from actual routes.
A Starlette/AnyIO deprecation warning may occur; it is not a failed assertion.
Windows asyncio socket-pair creation can fail with WinError 10013 in this sandbox;
record such failures honestly instead of disabling checks.

## Rendered web workflows

Use installed Edge and Playwright, without downloading another browser:

~~~powershell
Set-Location D:\NTHU-BITE\apps\client
$env:EXPO_PUBLIC_API_URL = 'http://127.0.0.1:8765/api/v1'
npm.cmd run export:web -- --output-dir artifacts/web
Remove-Item Env:\EXPO_PUBLIC_API_URL
Set-Location D:\NTHU-BITE
& .\backend\.venv\Scripts\python.exe scripts\web_smoke.py
~~~

The runner owns disposable API port 8765 and static web port 8766, creates synthetic
accounts/photos/catalog, runs real rendered workflows, saves screenshots under
.cache/web-screenshots, then closes only its own servers. Those ports must be free.
The static test bundle is separate from the normal dist export.

Sandbox ERR_NETWORK_ACCESS_DENIED can block the JS bundle or browser requests.
This is an unavailable runtime gate, not a pass. Run in a normal local terminal
when needed; do not bypass sandbox security. Core browser workflows passed before
this intermittent restriction reappeared.

## Phone/LAN rehearsal

Set EXPO_PUBLIC_API_URL to the laptop's LAN IP (not localhost), run uvicorn
--host 0.0.0.0 and Expo --lan on a trusted demo LAN. Add the exact browser origin
to CORS_ORIGINS if using a phone browser; native apps do not use browser CORS.
Do not expose this demo to the public internet.

Web GPS works on secure origins such as localhost; an HTTP LAN phone browser
usually denies GPS. Manual fallback is labeled. Native GPS requires a future
SDK-matched expo-location adapter (~55.1.14 in the installed Expo matrix), followed
by device permission/accuracy tests. Native fallback is currently implemented.
There is no background location tracking.
