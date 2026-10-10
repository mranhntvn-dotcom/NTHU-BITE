# Dependency diagnosis and recovery

Diagnosed 2026-10-10; evidence: docs/checkpoints/dependency-diagnosis.json.

- Python 3.13.15 and Node 24.20.0 are installed. backend/.venv exists.
- PowerShell's execution policy blocks npm.ps1; use npm.cmd and npx.cmd.
  Do not change machine execution policy.
- Default npm cache is outside the writable workspace. A workspace cache
  (.cache/npm) writes logs successfully, but registry requests still fail EACCES.
- Diagnostic DNS/TCP probes for registry.npmjs.org and pypi.org failed with
  PermissionError, errno 13 / WinError 10013 in the managed sandbox.
- No PIP_* or proxy configuration was present in the diagnostic process; checked
  user, virtualenv and ProgramData pip.ini locations were absent.
- pip reports no candidates for pinned FastAPI. Network denial prevents a
  meaningful remote package-index query; the empty result is not proof that
  the package/version does not exist.
- npm cache contains only Codex packages. No locally built pip wheels.
- Sandbox/network approval is disabled for this session. Do not retry unchanged
  installation commands or try to bypass sandbox restrictions.

## When environment permissions change

Update 2026-10-10: the user installed the Expo dependency tree and package-lock.
Expo port 8081 is reachable; npm typecheck, lint, Node tests and web export passed
in AUTH-FIX-01. This does not restore this agent's outbound registry permissions.
Backend FastAPI/uvicorn/SQLAlchemy/Argon2 packages remain absent, and port 8000
does not respond. Run scripts/run-local.ps1 -Setup from a normal user PowerShell
to install missing backend packages once and create the test account via API.

Use an ordinary user-owned PowerShell terminal with internet access. See
docs/RUNNING.md for one install command per environment. Keep the npm cache
inside this workspace if its default location remains inaccessible.
Do not overwrite source code or remove an existing environment to reinstall.

Direct Python requirement versions are pinned; transitive versions are not
yet locked. A client package-lock is now present and strict TS/lint/web export
passed; Expo install --check and full browser/API integration remain pending.
Record installation, expo install --check, typecheck/lint/export
and API tests before calling integration complete.

## Sources used for the client baseline

The selected SDK55 manifest follows Expo's official
[blank TypeScript template](https://raw.githubusercontent.com/expo/expo/sdk-55/templates/expo-template-blank-typescript/package.json)
and [SDK55 native module matrix](https://raw.githubusercontent.com/expo/expo/sdk-55/packages/expo/bundledNativeModules.json).
This is a documented baseline, not an installed or verified dependency graph.
