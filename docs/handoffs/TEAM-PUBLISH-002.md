# TEAM-PUBLISH-002 Handoff — publish snapshot and clear local test data

**Owner:** Direct project-leader assignment covering the current workspace\
**AI agent:** Codex\
**Branch / Issue:** team/development-baseline; direct assignment, no Issue supplied\
**Date:** 2026-10-15\
**Status:** Ready for review; local cleanup completed and publication authorized\
**Base:** a700d9e; existing feature work included by explicit publication request\
**Authorization (English translation):** “push the project to GitHub and remove unnecessary caches and the data I used for testing”

## Summary and scope

Publish the current approved Social/Together V2, notifications, camera/crop,
venue/dorm-testing changes and project documentation to the existing review
branch. Preserve installed dependencies, environment configuration, sourced real
NTHU catalog and other worktrees. Privately back up then clear local test data;
delete disposable caches/build outputs. No merge or public deployment.

## Changed files and contracts

- Current source/API/schema/client/test/documentation snapshot is described by
  [the feature handoff](SHARED-SOCIAL-TOGETHER-V2.md),
  [app description](APP-DESCRIPTION.md) and
  [progress report](PROJECT-PROGRESS-2026-10-15.md).
- `.gitignore`: exclude SQLite WAL/SHM/journal sidecars as well as database files.
- `apps/client/e2e/social-v2.mjs`: wait for actual successful post creation and
  composer dismissal before checking the feed; caption text also exists in the
  composer while publication is still pending.
- `DECISIONS.md`, `docs/APPROVALS.md`, this handoff and prepared PR description:
  record the new explicit publish/cleanup authorization and actual checks.
- Local cleanup scripts, DB/media/credential backups and runtime metadata are
  ignored local artifacts, excluded from the commit.

This task adds no runtime API, authentication, navigation or schema contract.
The published snapshot includes the previously approved additive migration0007;
teammates use the checked-in launcher/migration instructions.

## Actual verification

- Backend pytest: **153 passed**, one upstream Starlette/AnyIO warning.
- Backend/app/migrations/tests and browser bridge Ruff: **passed** with no cache.
  Initial cached Ruff invocation hit an old cache ACL denial; rerun passed.
- Client TypeScript and ESLint: **passed**; Node tests: **42 passed**.
- Root script unittest discovery: **31 run, one expected skip**, otherwise passed.
- Clean test web export: **passed**.
- Disposable real-HTTP startup/auth/provisioning/catalog/planner/profile/revocation
  smoke: **passed**.
- Browser workflow: initial run failed at an asynchronous publication assertion;
  test synchronization corrected; **real-HTTP rerun passed** all 11 workflow
  checks with no page errors. Uses disposable synthetic accounts, video-backed
  camera and simulated GPS; it does not prove physical-device camera/GPS.
- Clean normal web export with local API port8000: **passed**. Both test and
  normal generated outputs were subsequently removed as requested.
- Single-owner scope gates for food/social/together against `origin/main`:
  **failed**, as expected for the existing cross-feature baseline and coordinated
  snapshot. No exemptions, policy changes or misleading diff base were used.
  Logs retained privately in `.local/publish-session/scope-*.txt`.
- Post-cleanup SQLite0007 integrity/FKs and exact real-catalog preservation:
  **passed**. All user/activity tables and private media are empty.
- Restarted LAN app: rendered Edge login and browser-to-API fetch HTTP200,
  zero page errors; both iOS/Android SDK55 manifests/bundles HTTP200 with the
  current LAN API URL. No test account was recreated.
- Publication-path/credential-pattern audit: **passed**, no local data/cache/env/
  backup paths or matching credential strings in the selected source snapshot.
- Final Git/remote verification is performed at publication; the returned commit
  identifies the pushed snapshot. Physical-phone acceptance is not performed here.

## Local cleanup and runtime

Before cleanup: 12 users, 3 auth sessions, 4 posts, 4 Together sessions, 2 streaks,
3 streak events, 3 avatars, 1 daily plan, 16 notifications, relationship/poll/like/
comment/capture records and 4 meal photos. Catalog: three real venues/two real
shops plus two DEMO venues/eight DEMO dishes. Counts are observations at inspection;
the cleanup report captures exact counts immediately before the reset.

Stopped only verified task-owned FastAPI/Expo processes before resetting data.
Verified SQLite backup, copied private media and old test credential files:
`.local/backups/publish-cleanup-20261015-160830/`. Cleared user tables in FK order
with enforcement enabled, removed DEMO catalog and credentials, preserved exact
real catalog rows and revision0007, then vacuumed and checked integrity/FKs.
Final data: zero users/sessions/posts/Together/activity/streaks/photos, three
real venues/locations, two real shops, zero dishes. Discover/Planner therefore
have no dish catalog until reviewed food records are imported explicitly.

Removed `.cache` (1,312,463,029 bytes), Python bytecode/pytest/Ruff caches, Expo
state and generated web/test outputs. Old sandbox-owned cache ACLs initially
blocked deletion even outside the sandbox. A user-approved Windows UAC helper
recovered permissions only under the exact `.cache` path (without following
symlinks), then deleted it. Private operation reports are in
`.local/publish-session/` and the backup directory. Dependencies, local env,
existing backups and unrelated worktrees were retained.

Restarted the same LAN app without provisioning an account. Current runtime:
`.cache/run/hotspot-20261015-161115/`, metadata `.cache/run/hotspot-runtime.json`;
launcher PID14400, actual API PID7476, Expo PID16328 observed at startup.
Revalidate identities before stopping them later. Web: http://localhost:8081
or http://192.168.103.40:8081; Expo Go: `exp://192.168.103.40:8081`. Dorm mode
remains active. Current runtime logs/bundles/QR are newly needed artifacts;
old cache/screenshots/test databases were removed. Users must register again.
The obsolete `.local/runtime-local-server` snapshot was also verified inactive,
archived into the same private backup and removed from its old runtime location.

## Security, limitations and integration

No credentials, private media, local DB, cache, backup or local environment files
belong in the publication. The recovery backup intentionally retains old private
data only on this machine. Existing phone/browser session tokens become invalid.
Retain synthetic fixtures in source for repeatable tests; they are not live data.
Retain existing ignored `.local/worktrees` and installed `.venv`/`node_modules`.

Human review remains required before merging the review branch. No Issue is
marked Done and no PR is automatically approved or merged.

## Prepared PR

See [PR_TEAM_PUBLISH_002.md](../archive/prs/PR_TEAM_PUBLISH_002.md).
