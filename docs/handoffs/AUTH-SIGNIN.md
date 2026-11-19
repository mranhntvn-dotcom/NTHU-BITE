# AUTH-SIGNIN handoff

Date: 2026-10-10. User assignment: fix account creation/web access and create a test account with the highest permission.

## Finding and change

Expo dependencies and package-lock now exist, and port 8081 is reachable. Backend FastAPI/uvicorn/SQLAlchemy/Argon2 packages are absent; port 8000 does not respond. Registry and PyPI access in this managed session still fails with WinError 10013. No repeated install was attempted.

Login now shows service connection state and actionable field validation. Submit explains invalid input rather than silently disabling the button. Server validation is mapped to safe field-specific messages. Password stays in component memory for retries, is never logged or persisted, and clears on success/mode change.

scripts/run-local.ps1 -Setup provides user-terminal first-time setup, explicit Alembic migration, hidden loopback backend startup, health/browser CORS checks and existing Expo detection. It installs missing dependencies once and does not replace existing .env files, accounts or services. On failed startup it stops only a backend it created; successful backend PID/stop command and logs are reported.

scripts/create_test_account.py provisions test.account@example.com via existing health/register/login/me/logout routes. Random credentials are saved once in ignored .local/test-account.json before registration for retry recovery. It verifies the returned identity and revokes the verification session. It never resets a conflicting account or persists access tokens.

## Permission policy

No API/schema/auth bypass or new role was added. Every authenticated user currently has access to all implemented Food/Planner features and their own Profile. This is the highest supported permission. A question about additional administrator capabilities remains unanswered; do not silently introduce superuser access or weaken ownership checks.

## Actual checks

AUTH-FIX-01: 31 Node tests, strict TypeScript, ESLint and Expo web export passed.
AUTH-FIX-02: 11 real local HTTP test-server provisioning tests, 3 Windows launcher preflight tests and PowerShell parser passed. These tests do not run FastAPI or validate Argon2.
CP-06A: all 56 Python and 31 Node behavioral tests, Python/TS syntax, JSON and read-only existing DB integrity checks passed.
AUTH-FIX-03: API pytest blocked (pytest missing in backend venv); startup smoke blocked (FastAPI dependencies missing). Standalone live create_test_account.py also executed and failed safely: cannot reach FastAPI. No real account or credentials file was created.

Manual browser login, phone UI, full launcher startup/CORS and actual Argon2 authentication: NOT verified. Database remains empty and preserved. Do not report the app or privileged account as working based only on these source changes.

## Next session / user action

From a normal internet-enabled Windows PowerShell:

~~~powershell
Set-Location D:\NTHU-BITE
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1 -Setup
~~~

After the launcher reports account creation/reuse, open http://localhost:8081 and read the generated login details locally:

~~~powershell
Get-Content D:\NTHU-BITE\.local\test-account.json
~~~

Run AUTH-FIX-03 and backend checkpoints after dependency installation. The smoke now includes real test-account creation/reuse against a disposable FastAPI database; fix actual failures. Record manual browser authentication. See docs/RUNNING.md for logs, stop commands and two-terminal fallback. Preserve original planning docs and current source; do not retry unchanged failing package downloads in the managed session.
