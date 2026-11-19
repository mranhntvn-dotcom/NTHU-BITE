# SHARED-SOCIAL-TOGETHER-V2 Handoff

**Owner:** Leader-approved coordinated Food/Social/Together task\
**AI:** Codex\
**Branch / Issue:** team/development-baseline; direct assignment, no supplied Issue\
**Date:** 2026-10-15\
**Status:** Ready for code review; local backend/frontend running, dorm mode verified\
**Base:** a700d9e, existing dirty workspace preserved\
**Approval:** Direct instruction to implement all preceding feedback; subsequent
poll vote-change, first-confirmation venue lock, three named venues and temporary
GPS-free dorm testing. Recorded in DECISIONS.md and the implementation contract.

## Summary

Implemented persistent private notifications/unread badges, avatar positioning,
camera/crop Social posts, Question/Blog/Poll, likes/comments, and the venue-bound
two-participant/two-photo Together flow with one-time per-person shops, animated
meal cards and colored streak flames. Existing audiences/Friend/Block permissions
and streak/recovery policy remain server-owned. Temporary local dorm mode removes
the location requirement while retaining both confirmations, two camera photos,
and permanent explicit test provenance. No OS push or cloud dependency.

## Changed files

- `backend/app/modules/{social,together}` — validation, permissions, interactions,
  venue proposals/locking, two-photo completion/credit and activity producers.
- `backend/app/modules/{capture,notifications}` — new bounded capture tickets and
  private activity/read state; module interfaces avoid cross-feature table writes.
- `backend/app/modules/food/{models,schemas,interface,venues,import_catalog}.py`
  — sourced building GPS/shop configuration and validated optional references.
- `backend/app/core/{config,media}.py`, `backend/app/main.py`, `.env.example`
  — server testing switch, sanitized ratio crop, router wiring, schema/health/CORS.
- `backend/migrations/env.py`, `versions/v0007_social_together_v2.py` — additive
  schema; original migrations/columns/data retained.
- `apps/client/app/{_layout,login,notifications,post}.tsx`, tabs Social/Together/
  Profile; shared API/types/location — protected screens and current contracts.
- Client components AvatarEditor/PhotoCropEditor/CameraCapture/PostComposer/
  PostCard/MealCard/FlameStreak/VenuePicker/NotificationBell/UnreadBadge;
  BitePhoto/BiteTabBar/ConnectionsPanel/MemoryAlbum/tokens and notification provider.
- Expo config/package/lock — SDK55 camera, foreground location, image manipulation
  and Gesture Handler; existing Reanimated and local-only architecture reused.
- Backend regression tests/helpers; client transport tests; V2 browser suite,
  in-process QA adapter/bridge; launcher/migration/provisioning/database-check tools.
- API/schema/design/decision/run/verification docs, generated OpenAPI and sourced
  `docs/data/nthu-venues.json`; preceding plans link to the current contract.

Preexisting unrelated README.md, docs/README.md, docs/APP_DESCRIPTION.md and its
handoff were left untouched by this task. No commit/push/merge or Issue status edit.

## API / schema / shared impact

High impact coordinated changes are described in
[the current contract](../features/SHARED-SOCIAL-TOGETHER-V2.md) and API.md.
Migration0007 is additive over0006. Text-only posts use empty legacy media_key,
presented as null image_path. Historical V1 completion/credits/albums are preserved;
pending V1 sessions require cancellation/reinvitation; historical albums are now
read-only under the camera-only requirement. A new meal cannot opt into V1.

Per-session confirmation_mode is chosen by the server. Completed test meals have
physical verification=NULL under the old DB CHECK, plus permanent mode=test;
the API returns verification=test. Setting GPS true never relabels test history.
Pending test meals cannot continue when testing is disabled. GPS sessions cannot
use the testing method. Both modes still use the existing local streak counter.

Current defaults:10min camera/paired-photo freshness,120s paired confirmation,
50m GPS accuracy/100m pair proximity,100m sourced building radius; 2–4 poll options,
vote changes allowed, results after voting; flame milestones1/3/7/14/30.

## Actual checks

- Backend full: `python -B -m pytest -q --tb=line -p no:cacheprovider
  --basetemp ../.cache/pytest-full-v2-final` — **153 passed**, one upstream
  Starlette/AnyIO deprecation warning. Includes legacy preservation/privacy,
  capture ownership/retries/expiry, photo concurrency/re-take, GPS/venue locking,
  dorm switch isolation, poll changes and notification watermark/read isolation.
- Ruff app/migrations/tests/new QA bridge — **passed**.
- Client `npm run typecheck`, `npm run lint` — **passed**.
- Client `npm test` — **42 passed**; updated invite/confirmation contracts.
- Root script unittest discovery — **31 run,30 passed,1 expected skip** (missing
  dependencies branch skipped because packages are installed). Expected fake
  failure messages inside checkpoint tests are assertions of failure handling.
- `scripts/startup_smoke.py` — **passed real TCP HTTP**: disposable migrated DB,
  authentication/provisioning create+reuse/catalog/planner/profile/revocation.
- Clean test bundle (port8765) and clean normal `npm run export:web -- --clear`
  (local API port8000) — **passed**. Generated docs/openapi.json exported.
- Edge rendered V2 workflow — **passed in-process transport**, three synthetic
  browser accounts, actual compiled Expo UI and actual FastAPI via TestClient over
  stdio. Not mocked API responses and not evidence of browser TCP/CORS.
  `.cache/v2-render-1791998136403/social-v2-report.json` plus five screenshots.
  Simulated file-backed camera; GPS permission deliberately not granted in dorm
  test. Checked Question/no image, Blog/crop, like/comment, changed poll vote,
  exact friend-request notice target, two-photo completion/outsider denial,
  separate one-time shops, card sheet, avatar crop, read state after fresh sign-in,
  320px and desktop overflow; no JS page errors. Screenshots visually inspected.
- `scripts/database_check.py` — **passed** saved schema0007/integrity/FKs.
- `git diff --check` — **passed** (Git's normal LF/CRLF notices are not failures).
- Required scope commands for food/social/together, all `--base origin/main`:
  **FAIL as expected**. origin/main is older than the existing baseline:4011
  changed paths including baseline/cache/skills and shared files. Full logs:
  `.cache/scope-v2-{food,social,together}.txt`. No policy edit, fake base or blanket
  exemption used. Leader-approved coordinated task paths reviewed separately
  against a700d9e; this does not claim a single-owner gate passed.

Earlier failing runs were resolved: stale tests for pre-V2 inputs, an exact health
dictionary rejecting the new mode field, old verification CHECK rejecting a test
literal, and a browser test not waiting for photo submission. Browser's default
fake device supplied a2x2 frame despite larger track metadata; camera now checks
decoded image size and gives a retry message, using callback-compatible RN Web
image measurement. The QA camera explicitly supplies a synthetic640x480 video.
Some sandbox/parallel test runs hit Windows10013 socket denials (even escalated);
the final sequential full backend run passed. Earlier real-browser HTTP asset
loads were blocked by ERR_NETWORK_ACCESS_DENIED; in-process rendering is reported
separately rather than mislabeled real-HTTP E2E.

## Saved local setup and initial startup blocker (resolved)

Leader explicitly asked to install venues and temporarily disable GPS locally.
Saved DB upgraded with full old-row preservation verification; private backup:
`.local/backups/bite-before-0007-20261014T171249Z-88201752.db`.
Installed three sourced real buildings plus McDonald's/FamilyMart shop names;
DEMO data untouched. Local backend/.env now has TOGETHER_GPS_ENABLED=false;
other configuration is preserved. Venue configuration is repeatable and refuses
reserved-ID collisions. On-site calibration remains outstanding; building
circles overlap and do not prove a specific shop.

At the initial handoff, local launcher -NoWeb was **blocked** by the preexisting backend on8000.
It is Python PID2212, confirmed as NTHU BITE Local API by its OpenAPI title/routes
and the exact PID in this workspace's backend-20261014-231737-11032.err.log.
It returned500 on health with the upgraded schema and required restart.
Initial sandbox port enumeration returned no readable listener; an elevated
check later identified it. Windows denied Stop-Process even with tool escalation;
no unknown service was killed or alternate shared-DB backend started. Human must
stop that old BITE terminal/process with sufficient OS permissions, then run:

```powershell
Set-Location D:\NTHU-BITE
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-local.ps1
```

Open http://localhost:8081. Create a **new** Together invitation, select a canteen,
accept on the other account, use Confirm dorm test (no GPS) on both, then take
one photo each. Old pending meals do not silently change policy/mode. Set
TOGETHER_GPS_ENABLED=true and restart later to restore GPS. The launcher preserves
unknown processes and does not overwrite accounts/configuration.

### Startup follow-up resolved — 2026-10-15

The user reported the same occupied-port error. Reconfirmed PID2212 by the live
port, exact process creation time, this workspace's original Uvicorn log and the
API's OpenAPI title/routes. Normal Stop-Process still returned Access denied;
the current shell was not Administrator. An elevated Windows/UAC helper then
successfully stopped **only** that verified process. Helper/result are ignored
under `.cache/restart-bite-20261015`; it refuses changed identity/PID reuse.

`run-local.ps1 -NoWeb` then passed: schema0007 ready, repeatable sourced venue
configuration passed, backend started (launcher PID3384), existing dedicated test
account reused. Expo is running via `npm run web` at http://localhost:8081.
Health returns status=ok, schema_version=0007, together_confirmation_mode=test.
The live web root returns200 and Metro reports packager-status:running.

Real HTTP Edge validation now passed against the **live** localhost app:
bundle/login loads, dedicated existing test account signs in, Together displays
the GPS-disabled dorm banner, no page errors; the QA login was revoked afterward.
Evidence `.cache/restart-bite-20261015/live-report.json` and `live-dorm.png`.
One initial verification failed during cleanup because it hard-coded127.0.0.1
instead of using the app's actual localhost API origin; corrected the QA helper
to use the login response origin and the complete check passed. No application
source, auth policy or private user content changed in the restart itself.

Rerunning the user's exact command exposed a second startup bug: PowerShell5.1
returns Metro's `/status` application/octet-stream body as `byte[]`. Calling
`.Trim()` on that body made Test-ExpoReady silently return false, incorrectly
reporting the running Expo server as an unrelated service on8081. Updated only
`scripts/run-local.ps1` to decode UTF-8 bytes (retaining string responses) before
checking the existing exact readiness sentinel. Port/process safety is unchanged.

Final `powershell.exe -ExecutionPolicy Bypass -File .\scripts\run-local.ps1`
now **exits0**, reporting healthy backend, reused account and existing Expo on8081.
Launcher preflight unittest: **3 run,2 passed,1 expected dependency-absence skip**.
`git diff --check` passed. Full application suites were not rerun for this small
PowerShell-only readiness fix; the real live browser check above remains valid.
Native/device GPS remains unverified as previously stated.

## Remaining human validation and privacy

Native iOS/Android builds, real camera permission-denial/retry, physical pan/pinch,
GPS at the three buildings, reduced-motion/font/accessibility on real devices,
and on-site geofence calibration were **not run**. Browser tests use synthetic
camera/GPS fixtures and never prove real location/capture authenticity. Review
the coordinated contract before merging. No claims of public-release readiness,
current completion percentage, Python grading percentage or completed device QA.

User GPS samples remain transient, bounded, not in responses/notifications/DB;
building snapshots are public catalog coordinates. Private sanitized images
require current auth/audience or participant+friend permission. Account switching
clears notification state. No credentials/private DB/media/backups are source.
Existing auth session policy and owner-only avatar readers remain unchanged.
