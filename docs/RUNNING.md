# Run NTHU BITE on Windows PowerShell

The web client is installed, but live FastAPI authentication is NOT verified in
this restricted session. Backend downloads are blocked by WinError 10013;
the commands below must be run in a normal terminal with internet access.
Python 3.13.15 and Node 24.20.0 are the recorded environment.
There is no GitHub, cloud account, deployment or Docker requirement.

## Recommended: start both services and create the test account

Account creation requires FastAPI as well as Expo. Running only npm run web
loads the page but cannot register or authenticate users. Expo is now installed;
frontend strict types, lint, and web export passed. Backend packages remain absent
in this managed session, so no live test account has been created here.

Run from an ordinary user PowerShell with internet access:

~~~powershell
Set-Location D:\NTHU-BITE
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1 -Setup
~~~

ExecutionPolicy applies to this child PowerShell only; machine policy is unchanged.
The launcher installs missing dependencies once, preserves existing .env files,
runs Alembic, starts a hidden loopback backend, checks health and browser CORS,
and creates or reuses the test account through the normal registration/login API.
If Expo is already running on 8081, reload its browser tab. Otherwise the
launcher runs it in the terminal. Open http://localhost:8081.
Backend logs are in .cache/run; its PID and exact Stop-Process command are printed.
On startup failure the launcher stops only the backend process it created.

Test email: test.account@example.com. The password is randomly generated and
stored once in an ignored local file. In another PowerShell terminal:

~~~powershell
Get-Content D:\NTHU-BITE\.local\test-account.json
~~~

The account has access to every currently implemented authenticated feature:
Discover, Planner, and its own Profile. The current schema has no administrator
role; no ownership check is bypassed. A separate admin policy awaits owner input.
The account tool refuses to reset an existing account with a different password.
It stores no access token and revokes its verification session before returning.

For subsequent runs omit -Setup. For backend/account setup while preserving an
already running web process, add -NoWeb. Nonmutating dependency diagnosis:

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1 -CheckOnly
~~~

Exit 2 means missing packages. Launcher full startup and real account provisioning
remain unverified until backend packages are available. API provisioning behavior
was tested against a disposable local HTTP test server, not FastAPI.

## Checks that work without dependency installation

From the project root:

~~~powershell
Set-Location D:\NTHU-BITE
python scripts/checkpoint.py status
python scripts/checkpoint.py finish CP-00
python scripts/checkpoint.py finish CP-01A
python scripts/checkpoint.py finish CP-01B
python scripts/checkpoint.py finish CP-02
python scripts/checkpoint.py finish CP-03A
python scripts/checkpoint.py finish CP-04A
python scripts/checkpoint.py finish CP-04B
node --test apps/client/tests/validation.test.mjs
~~~

These checks cover checkpoint recovery, actual SQLite constraints/imports,
the planner, rate limiting and client networking/session logic. They do not
substitute for API, TypeScript, Expo or manual device checks.

## Backend: first-time install and explicit migration

Use npm.cmd/npx.cmd below to avoid changing PowerShell execution policy.
No virtualenv activation is needed.

~~~powershell
Set-Location D:\NTHU-BITE
if (-not (Test-Path backend\.venv\Scripts\python.exe)) { python -m venv backend\.venv }
& .\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Backend dependencies could not be installed. See docs/DEPENDENCIES.md." }
Set-Location backend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
& .\.venv\Scripts\python.exe -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw "Migration failed. Do not start the server or delete the database." }
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
~~~

Leave this terminal running. Open http://127.0.0.1:8000/docs to inspect the API.
Health: http://127.0.0.1:8000/api/v1/health.

An empty SQLite database was initialized during this session in backend/data/bite.db
using the tested dependency-free v0001 bootstrap. Alembic uses the same revision.
If the database is absent and downloads remain blocked, initialize SQLite only:

~~~powershell
Set-Location D:\NTHU-BITE
New-Item -ItemType Directory -Force backend\data | Out-Null
Set-Location backend
python -m migrations.bootstrap --database data/bite.db
~~~

This initializes SQLite only; it does not make FastAPI available without packages.
It refuses unknown existing schemas and preserves known v0001 records.
Never run downgrade on real data. Future revisions use Alembic.

## Client: second terminal, install and run in browser

~~~powershell
Set-Location D:\NTHU-BITE\apps\client
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd install --cache ..\..\.cache\npm
if ($LASTEXITCODE -ne 0) { throw "Client dependencies could not be installed. See docs/DEPENDENCIES.md." }
npx.cmd expo install --check
if ($LASTEXITCODE -ne 0) { throw "Expo dependency mismatch. Resolve before starting." }
npm.cmd run web
~~~

Open http://localhost:8081. Register a synthetic account, explore the catalog,
generate a budget plan, edit your profile and sign out.
Browser sessions are memory-only: refresh requires signing in again.

The selected client uses Expo SDK 55 and its documented module matrix; it is
not claimed to be the newest SDK. A compatible Expo Go/development build is
required on phones. The npm graph and lockfile have not been resolved yet.
After a successful npm install, keep package-lock.json. If Expo identifies a
version mismatch, inspect it and use npx.cmd expo install --fix once as needed;
then rerun typecheck/lint/export and record any manifest/lockfile changes.

## Two devices over a trusted private LAN

Stop the backend with Ctrl+C and run:

~~~powershell
Set-Location D:\NTHU-BITE\backend
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
~~~

In the client terminal, replace the example address with this laptop's IPv4
address from ipconfig. A phone's localhost refers to the phone, not this laptop.

~~~powershell
Set-Location D:\NTHU-BITE\apps\client
$env:EXPO_PUBLIC_API_URL = "http://192.168.1.20:8000/api/v1"
npm.cmd start
~~~

Use compatible Expo Go on the same private LAN. Native requests do not require
browser CORS changes. A LAN browser origin must be explicitly added to the
backend CORS_ORIGINS JSON array in backend/.env; localhost origins are default.
No firewall settings are changed by project scripts. Campus networks may block
peer connections; use a known-good private hotspot and synthetic credentials.
Local HTTP is unencrypted; follow root QUALITY_SECURITY_DEMO.md.

## Data and scope

Catalog starts empty: no real campus data was provided and no demo seed is enabled.
See docs/DATA.md and the empty catalog template for validated human-supplied import.
The importer inserts only and rolls back on existing-ID collisions.

Account, Discover, Planner and Profile screens are source-written, not manually
verified. Visuals use platform defaults pending exact palette/icon approval.
Social/Together tabs explicitly state unavailable; their flows are not implemented.

## Required checks when dependencies are available

~~~powershell
Set-Location D:\NTHU-BITE
python scripts/checkpoint.py finish CP-01
python scripts/checkpoint.py finish CP-03
python scripts/checkpoint.py finish CP-04
python scripts/checkpoint.py finish CP-05
python scripts/checkpoint.py finish CP-06
& .\backend\.venv\Scripts\python.exe scripts\startup_smoke.py
& .\backend\.venv\Scripts\python.exe scripts\export_openapi.py
~~~

These commands save checkpoint results and handoffs. The standalone startup smoke
uses a disposable synthetic database, never the working database. Then follow
docs/MANUAL_TESTS.md and record actual observations. Do not mark unrun UI steps passed.
