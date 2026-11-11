# AUTH-USERNAME Handoff — username/password registration and login

**Owner:** Project leader, direct assignment\
**AI agent:** Codex\
**Branch / PR / Issue:** Existing feature/food-discovery-sorting; no Issue supplied;
local PR draft, prior dirty work preserved\
**Date:** 2026-10-11\
**Status:** Ready for Review — local snapshot app running

## Summary

Registration and login show only Username and Password. Email and display-name
inputs are removed; new profiles use the normalized username as display name,
which remains editable. New usernames are 3–30 ASCII letters/digits/dots/
underscores, start with a letter/digit and are trimmed/lowercased. Passwords stay
10–128 characters and are never normalized. Duplicate usernames return409;
unknown username/wrong password share401. Existing accounts can use their old
email in the Username field with their existing password.

## Changed files

- backend/app/modules/auth/{models,schemas,router}.py: username identifier,
  validation and creation/login/Profile behavior.
- apps/client/app/login.tsx, app/(tabs)/profile.tsx, src/api/types.ts,
  src/auth/form.ts: two-field forms, typed contract, validation and Profile.
- backend/tests/{conftest,test_auth,test_avatar,test_connections,
  test_social_together}.py and client tests: updated fixture/auth inputs and
  username/legacy-account/security regressions; Together tests use existing
  Friend IDs for the newly registered users.
- apps/client/e2e/{auth-username,workflows,ui-review}.mjs: focused Auth browser
  regression and updated existing Auth locators; other workflow behavior retained.
- scripts/{create_test_account,rotate_test_credentials,startup_smoke,
  test_test_account,test_run_local}.py and run-local.ps1: username test tooling,
  separate new credential-file path and old-file preservation.
- DECISIONS.md, PRODUCT_SCOPE.md, docs/{APPROVALS,API,SCHEMA,RUNNING,RESUME,
  PROGRESS}.md, docs/openapi.json, this handoff and PR draft: updated contracts,
  authorization and operational evidence.

Ignored local runtime helpers/records/logs remain in .local/runtime-local-server.
Existing unrelated Food source/tests/contracts and all prior handoffs are preserved.

## API / schema / shared-contract impact

Medium Auth/client/API impact authorized by the user's direct username/password
instruction, recorded in DECISIONS.md and docs/APPROVALS.md.
Register/login bodies require username/password; email bodies are rejected.
Register's optional API display_name is retained for existing integrations;
neither form asks for it. Profile exposes username instead of email. Old clients
and frozen Lead exports require this matching client/API update before use.

No DDL, migrations, schema-version or dependency change. User.username maps to
the existing unique physical users.email column. The internal email synonym
preserves legacy Together lookup; new Together users use Friend code/ID. No
email is fabricated. Stable user IDs, password hashes, old identifiers, sessions,
relationships and ownership are preserved. Password/session/privacy policy is
unchanged; no Google/Firebase/Supabase integration.

## Actual tests and results

- Final backend pytest tests, fresh isolated basetemp:138 passed, including
  legacy Together email lookup through the retained ORM synonym. One existing
  Starlette/AnyIO deprecation warning. Earlier pre-final suite:137 passed.
- Client npm test:40 passed; typecheck/lint passed.
- Username provisioning script tests:11 passed. Launcher preflight:2 passed,
  1 skipped because installed packages make the missing-dependency case inapplicable.
- Ruff app/tests/changed Python tooling:passed after correcting line lengths.
- Real FastAPI startup_smoke:passed Auth/create-reuse/catalog/Planner/Profile/
  revocation using disposable SQLite and private test credentials.
- OpenAPI export:passed; live registration/login require username/password,
  live Profile has username and omits email.
- git diff --check:passed with existing line-ending notices.
- Original saved SQLite SHA256/revision verified unchanged at0004 after startup.
- Real Edge against the live snapshot/Expo server:final run passed two-field
  registration/login, invalid username, case normalization, Profile and logout
  at320/390/1024; duplicate username and wrong password verified at320. No page
  errors or horizontal overflow. Screenshot390 reviewed. Evidence:
  .cache/auth-username-20261011/browser-03/browser-report.json and login screenshots.

Initial pytest invocation failed because its basetemp parent did not exist:
41 tests passed and86 fixture setup errors. Parent was created and the full suite
then passed. Initial Ruff found seven line-length errors; all corrected.
First browser run passed320/390 but exceeded the unchanged10-auth-attempts/IP/
minute limit at1024. It correctly received429. Harness now tests error paths once,
using eight Auth requests total. Second run hit a premature textbox-count
assertion after logout; replaced immediate count with awaited rendering checks.
Failures remain in .cache/auth-username-20261011/browser-01 and browser-02.
Final third browser run passed; no production rate-limit change was made for QA.

Not run: physical iOS/Android, native keyboard/autofill, new production web export,
full old multi-account browser journeys or integrated release acceptance.

## Known problems / incomplete criteria

No username-change/password-recovery feature is added. Legacy accounts retain an
email-shaped identifier. Original saved DB remains0004 and requires separately
approved migration to0005; new API data continues in the existing runtime snapshot.
Older branch/export Auth contracts require coordination before integration.

## Integration notes and next agent instructions

Keep existing Expo8081/API8000 available at http://localhost:8081. Backend is
restarted against the same private snapshot, with ownership verified via recorded
launcher PID, its Python child, executable paths and actual port8000 ownership.
Windows venv Python is a launcher: the port-owning child PID differs from the
recorded launcher. Do not blindly stop either historical PID.

Runtime DB/media and launch metadata remain under .local/runtime-local-server;
new accounts/user actions persist there. The original saved DB is untouched.
If the owned snapshot service has stopped and8000 is free, use from root:

```powershell
& .\backend\.venv\Scripts\python.exe -B .local/runtime-local-server/start.py start
```

New generated demo credentials use ignored .local/test-account-username.json;
old .local/test-account.json is preserved. Credentials were not printed.
Do not copy snapshot data over the original or run the saved-DB launcher blindly.
No merge, push, cleanup of old artifacts or public deployment occurred.

## Security/privacy notes

Argon2id hashes, dummy-hash verification, random revocable sessions, throttling,
token-only persistence and server-side access checks remain. Username/password
inputs reject extra identity fields. Passwords/tokens are absent from API profiles,
error bodies and logs/evidence. Runtime artifacts contain private account data
and remain local/ignored; QA accounts are synthetic.
