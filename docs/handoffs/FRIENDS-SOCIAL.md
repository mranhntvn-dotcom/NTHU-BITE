# FRIENDS-SOCIAL Handoff — Friend, Follow and audiences

**Owner:** Accounts/Social B; Together C integration review  
**AI agent:** Codex  
**Branch / PR / Issue:** existing feature/mvp-completion; direct assignment;
no supplied GitHub Issue, PR not published  
**Date:** 2026-10-11  
**Status:** In Progress — API/build passed; browser/device and local upgrade outstanding

## Summary

Implemented reciprocal personal-code/QR Friend with explicit acceptance,
decline/cancel/unfriend; independent one-way Follow; Block/Unblock. Social has
Private/Friends/Community, opt-in audience editing and own/following/friends/
community feeds. Community is every signed-in BITE account, not verified NTHU
membership. Feed rows and images enforce audience and either-direction block.

Eat Together invite/accept/confirm requires current accepted friendship.
Shared Memories list/add/image requires original session participation AND current
friendship. Other friends gain no access to a pair's album. Unfriend/block revokes
historical album access but retains data; reconnecting restores it. Old meal/
streak history remains participant-only; pending sessions stay cancellable without
friendship. Streak/GPS/recovery rules are unchanged.

Client adds connection sheets, code/QR, paginated lists, audience/post options and
Together friend picker. Same five tabs/no-green styling. Other users' avatars stay
initials until broader reading is approved. QR is locally generated PNG: scan
with a phone QR reader and paste code; in-app camera scanning is not implemented.
No widget/push or Wrapped is implemented. [Product analysis](../PRODUCT_STRATEGY.md)
contains sources and proposals, not permission to contact organizations/publish.

## Changed files

- backend/app/modules/social/{models,schemas,router,connections,interface}.py:
  relationship persistence, APIs, authors and access policy.
- backend/app/modules/auth/interface.py; together/{router,schemas}.py:
  account-ID interface, current-friend checks, friend_id invite, friendship_active.
- backend/app/main.py, migrations/versions/v0005_connections.py, requirements.txt,
  food/import_catalog.py: new router/revision, additive migration, QR and importer.
- backend/tests/test_connections.py, test_connections_migration.py,
  test_social_together.py, test_auth.py: privacy/concurrency/preservation/backup
  coverage and updated existing fixtures.
- apps/client/src/api/{types,client}.ts, components/ConnectionsPanel.tsx,
  app/(tabs)/{social,profile,together}.tsx: typed UI, explicit own Profile grid.
- apps/client/tests/connections.test.mjs; e2e/{workflows,ui-review}.mjs:
  own-feed/QR safeguards and updated rendered flows.
- scripts/migrate_local.py, run-local.ps1, test_run_local.py,
  create_test_account.py, test_test_account.py, database_check.py:
  private backup/row preservation, revision/preflight checks and old-server error.
- Root decisions/scope/architecture; feature/strategy/API/schema/OpenAPI/
  dependency/running/manual/resume/UI/verification/checkpoint/handoff/PR docs.

## API / schema / shared-contract impact

Leader explicitly approved code/QR mutual Friend, unfriend/block, independent
Follow, three audiences, exact Community reader scope and Friend requirements.
Audience expansion and current-friend historical album access are High privacy
impact under this direct assignment. Other choices remain OPEN.

Migration0005 adds friend_codes/friendships/follows/blocks and posts.visibility,
default Private. No fabricated friendships from old Together sessions or media
file changes. API adds author/audience/follow fields, relationship endpoints,
owner audience PATCH, feed scope, friend_id invite and friendship_active. Existing
email invitations remain supported but now require friendship.
See [API](../API.md), [schema](../SCHEMA.md) and generated openapi.json.

qrcode==8.2 is a small Python addition (45KB downloaded wheel), using existing
Pillow; no frontend/remote/cloud QR dependency. Normal install failed WinError10013,
escalated install succeeded. Fresh environments use requirements or launcher -Setup.

## Actual tests and results

- Final backend pytest: **121 passed**, one existing Starlette/AnyIO deprecation.
  Concurrency, direct-image audience matrix, Follow vs Friend, block/unblock,
  participant+current-friend albums, old rows and backup/idempotent upgrade covered.
- Ruff backend app/tests/migrations and migration/preflight scripts: passed.
- npm.cmd test: **39 passed**; TS typecheck and ESLint passed.
- Clean test export and normal export -- --clear passed; E2E node --check passed.
  Normal dist uses localhost:8000; test artifacts use 127.0.0.1:8765.
- Script provisioning: **11 passed**. Launcher preflight: **2 passed, 1 skipped**
  because the missing-packages case doesn't apply to the installed environment.
- git diff --check passed, with existing Git CRLF conversion warnings only.
- Rendered multi-account suite: **FAILED/UNVERIFIED**. Local JS was denied with
  ERR_NETWORK_ACCESS_DENIED normally and after escalation; no interactions ran.
- Physical iOS/Android, QR scan, native GPS, accessibility/human design approval
  and public release: **NOT RUN**.

Failure history retained: initial120 passed with sandbox cache/cleanup warnings;
default Windows Temp with escalation yielded79 fixture permission errors/41 passes.
Fresh workspace Temp eliminated that and exposed a misplaced Friend check:
119 passed/1 failed. Moved it from cancellation to confirmation; subsequent120
and final121-test runs passed. No failed run is counted as a successful gate.

Python reproduction from backend: .venv/Scripts/python.exe -m pytest -q
--basetemp <NEW nonexistent workspace-temp-dir>
-o cache_dir=D:/NTHU-BITE/.cache/friends-pytest-cache --tb=short.
Prior disposable runs are .cache/friends-pytest-20261011-a/b/c; never blindly
reuse/delete paths to resolve Windows Temp errors.

## Known problems / incomplete criteria

LIVE port8000 was verified as NTHU BITE schema0004, Python PID13592 at inspection.
Windows denied stopping it normally and after escalation. No saved-DB migration
was applied; old backend still runs0004. Tests use disposable0005 databases.
New feature code is not available from that old process.

Stop the confirmed old backend from its owning terminal/Windows session, then
run the launcher. It checks port, privately backs up SQLite, upgrades and verifies
all original columns/rows, then starts0005. Verify CURRENT PID/identity before
manual stop; PIDs change. See [RUNNING](../RUNNING.md).

New UI builds but rendered/device flows are unverified. Moderation/reporting,
anti-spam operations, stable hosting/distribution, Locket widgets and Wrapped
remain incomplete. Earlier daily nutrition/retention and broader-avatar decisions
are still pending; shared memory editing/deletion remains OPEN.

## Integration notes and next agent instructions

Preserve all existing staged/unstaged work/current branch. No commit/push/merge or
Issue Done. Read latest DECISIONS before older own-only Social/album wording.
Follow never grants Friend privilege; accepted Friend doesn't create follows.
Use semantic tab locators in web tests and clear Expo cache when changing API URL.
Do not reuse older visual screenshots as new relationship acceptance evidence.

## Security/privacy notes

Server owns identities/time; forged extra fields rejected. Relationship/Together
writes serialize before policy reads. No static media mount, token query URLs,
email directory, broader avatars or raw GPS. QR contains no auth credentials.
Unblock never restores connections; private album rows remain retained.
Backup DBs include private account/session data and stay ignored under .local/
backups; never publish them or print their contents.
