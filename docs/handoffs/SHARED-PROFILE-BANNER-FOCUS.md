# SHARED-PROFILE-BANNER-FOCUS Handoff — banner crop and profile avatar

**Owner:** Coordinated Social / shared presentation and schema

**AI agent:** Codex; no delegation

**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct leader assignment, no GitHub Issue or PR created

**Date:** 2026-11-08

**Status:** Implementation complete; verification recorded below, human UI acceptance pending

**Owner scope / base commit:** `46b1f797614ab04d966f4d207de28013ec5ea970`;
scope check uses the available `origin/main`. The workspace was already dirty.
No stash, reset, checkout, branch switch, commit, push or merge was performed.

**Shared changes and approval:** The project leader's direct assignment
SHARED-PROFILE-BANNER-FOCUS explicitly approves the banner focus API/DB addition
and profile layout changes. The existing exact-head startup and local tools also
needed small schema-version updates so an explicitly upgraded 0017 database can
start, pass health checks and accept the existing catalog import. No ownership
policy or scope exemptions were changed. Affected owners review before merge.

## Summary

Banner surfaces and editor previews now use a 4:1 crop. Profile bounds are
90–260px instead of 120–320px, and Person uses the shared aspect ratio. Saved
vertical focus travels with every banner descriptor. Image and native video
cover geometry uses measured container and natural media sizes; saved video uses
its poster's dimensions. Web video uses CSS object-position. Local video preview
dimensions come from video metadata before an upload/poster exists.

The editor supports vertical PanResponder dragging, bounded 0–100 focus, Move up
and Move down buttons in steps of 10, and an adjustable accessibility label/value.
New file selection starts at 50. Save includes focus with a new file, or sends a
focus-only PATCH for an existing file. Cancel discards preview changes; a conflict
keeps changes available with the existing explicit reload action. All new UI and
documentation text is English.

The main avatar stage is 260–330px compact / 340–460px wide, bottom-aligned to the
hero and stretched to its panel width. Hero bottom padding is zero. Customize
avatar is an absolute top-right pill with the existing >=48px control target.
Notices and preview guidance follow the tabs, keeping the stage adjacent to them.
Identity content was preserved. No avatar source, asset or catalog file was edited.

## Changed files

- `apps/client/app/(tabs)/profile.tsx` — banner bounds, larger bottom-aligned stage, overlaid customize action and adjacent tabs.
- `apps/client/app/person.tsx` — use shared 4:1 surface and saved focus.
- `apps/client/src/api/presentation.ts` — focus field/default, upload argument and focus PATCH method.
- `apps/client/src/profile/BannerSurface.tsx` — measured focus crop, preview override and crop overflow reporting.
- `apps/client/src/profile/BannerVideo.tsx` — native crop bounds and local metadata sizing.
- `apps/client/src/profile/BannerVideo.web.tsx` — object-position and local metadata sizing.
- `apps/client/src/profile/BannerEditor.tsx` — drag/accessibility/buttons and explicit file/focus save paths.
- `apps/client/src/profile/bannerLayout.ts` — shared cover and bounded drag calculations.
- `apps/client/tests/banner-focus.test.mjs` — API payload/transport regression.
- `apps/client/tests/banner-layout.test.mjs` — portrait/wide/resized crop and drag boundary regressions.
- `backend/app/modules/club/presentation.py` — persisted focus, strict inputs and revision-checked focus mutation that preserves files.
- `backend/migrations/versions/v0017_banner_focus.py` — additive checked column, default 50, forward-only migration.
- `backend/tests/test_profile_banner.py` — defaults, image/video focus save/PATCH, access, file preservation, validation, stale writes and migration preservation.
- `backend/app/main.py` — require/report schema 0017.
- `backend/app/modules/food/import_catalog.py` — allow the existing importer on known additive schema 0017; no catalog behavior change.
- `backend/tests/test_migrations.py` — expected current head 0017.
- `backend/tests/test_club_migration.py` — preservation checks target 0017, including local migration helper.
- `scripts/migrate_local.py` — recognize/upgrade/back up/verify 0017 while preserving older rows.
- `scripts/database_check.py` — expect/report 0017.
- `scripts/create_test_account.py` — recognize 0017 health.
- `scripts/test_test_account.py` — align the synthetic health response.
- `scripts/run-local.ps1` — recognize/report 0017 health and migration target.
- `docs/API.md` — focus contract, errors, rendering and editor behavior.
- `docs/SCHEMA.md` — new 0017 head and preservation notes.
- `docs/openapi.json` — regenerated actual FastAPI contract.
- `docs/handoffs/SHARED-PROFILE-BANNER-FOCUS.md` — this handoff and prepared PR description.

## API / schema / shared-contract impact

Migration **0017**, down_revision **0016**, adds non-null integer
`profile_banners.focus_y`, server default 50 and CHECK 0–100. SQLite adds the
column without a table rebuild; existing rows, versions, revisions, timestamps
and file keys remain intact. Downgrade raises a forward-only error.

GET descriptors include focus_y, with 50 for absent/removed banners. PUT accepts
optional strict integer focus_y 0–100, default 50. PATCH `/club/banner/focus`
requires `{focus_y, revision}`, derives the owner from the session, serializes
the revision comparison under a SQLite write lock, and increments the revision
and server timestamp. It preserves the version, media and poster bytes/URLs.
Stale revision is 409; no banner at the current revision is 404; malformed input
is 422. Other-person descriptors retain canonical profile permissions. Removal
resets focus to 50 and keeps the existing revision tombstone behavior.

Run an explicit backed-up upgrade on a private database copy before starting
0017 source. No saved/demo database, media directory, environment or active
preview was upgraded or replaced by this task. No dependency was added.

## Actual tests and results

- `cd apps/client && npx tsc --noEmit` — passed, exit 0.
- `cd apps/client && npm run lint` — passed, exit 0.
- `cd apps/client && node --test --test-isolation=none tests/banner-focus.test.mjs tests/banner-layout.test.mjs` — **4 passed**.
- `cd apps/client && node --test --test-isolation=none tests/*.test.mjs` — **68 passed, 1 failed**. Existing `real localhost HTTP round trip sends login JSON and authenticated filters` cannot bind 127.0.0.1 (`listen EPERM`) under the sandbox. It was not changed or skipped. Default Node test subprocess isolation also encounters stream permission errors, so the suite was run in one process.
- Requested backend command using `../.venv/bin/python -m pytest tests/test_profile_banner.py tests/test_banner_limit.py tests/test_table_profile_acceptance.py -q` — attempted with a 20s timeout; stalled in Starlette TestClient's AnyIO portal and exited 124. A minimal independent socketpair reproduction confirms Unix socket writes return EPERM. No application/test fixture was modified to conceal this.
- Same requested backend files via `../.venv/bin/python /tmp/banner_pytest_runner.py tests/test_profile_banner.py tests/test_banner_limit.py tests/test_table_profile_acceptance.py -q` — **41 passed**, one upstream Starlette/AnyIO deprecation warning, 12.20s. The temporary runner only adds periodic asyncio polling so cross-thread callbacks wake despite denied socket writes. It does not replace HTTP handlers, authentication, DB transactions, media processing or assertions. All databases/media in these tests are disposable synthetic fixtures.
- Full backend suite via `cd backend && ../.venv/bin/python /tmp/banner_pytest_runner.py -q` — **460 passed**, one upstream Starlette/AnyIO deprecation warning, 131.08s. The final focused run also exercises the added animated-banner parameter case.
- `.venv/bin/ruff check backend/app/modules/club/presentation.py backend/migrations/versions/v0017_banner_focus.py backend/tests/test_profile_banner.py` — passed.
- `.venv/bin/python scripts/export_openapi.py` — passed; reviewed generated changes for the added focus contract.
- `git diff --check` on the tracked task files — passed.
- `python3 scripts/check_scope.py --help` — passed (`python` is unavailable on PATH; Python 3 is present).
- `python3 scripts/check_scope.py --owner social --base origin/main` — **failed**, exit 1, 4,810 changed paths in the existing mixed/shared workspace. No exemptions or alternate base were used; this is a workspace scope report, not a clean task-only PR claim.
- `python3 scripts/source_metrics.py --output /tmp/banner-focus-source-metrics.json` — passed its engineering line threshold: Python 64.80% of nonblank lines, 45.22% of bytes at measurement time. Includes first-party tests/tools, excludes dependencies/generated/agent files. Concurrent work can change these numbers; the TA's actual grading definition is unverified, so this is not a coursework-compliance claim.

## Not verified / risks / human follow-up

- Manual browser and physical Android/iOS UI were **not run**. Verify top/center/bottom crops for tall photos, GIFs and videos; drag versus sheet scrolling; Move buttons/keyboard/screen reader; save/cancel/reload; reduced-motion poster and native video placement.
- Verify wide/narrow/short viewports with the concurrently changing chibi model: feet near tabs, readable identity, options/customize access and no text/model collision. This task changes the stage container only; camera/model framing remains the avatar agent's work.
- No web/native export, Windows PowerShell execution, real LAN/TCP test or saved-data migration was performed. The sandbox prevents the existing localhost HTTP test from running successfully.
- Split and review the dirty workspace before integration. The scope gate cannot certify this task alone while other owners' changes are present.
- Migration 0017 must remain the single coordinated successor of 0016. Preserve original DB/media and upgrade a backed-up private copy for manual testing.

## Security/privacy notes

The owner is always the authenticated user. No client owner IDs, remote media
URLs or location claims were added. Focus accepts strict integers only. Existing
media limits, normalization, private readers and no-store protections remain in
effect. Focus-only writes retain both files and versioned URLs; replacement and
removal still invalidate retired media. No secret, private image or user DB was
read into the handoff or added to source.

## Prepared PR description

**Title:** Adjust profile banners and persist vertical crop focus

Profile banners now use a shorter 4:1 crop with a saved vertical position.
Users drag the preview or use accessible Move up/down controls, then explicitly
save. Focus-only edits use revision-checked PATCH without replacing media.
Migration 0017 adds the checked defaulted focus column; startup/local helpers
recognize the new head. The profile avatar is larger and rests above its tabs,
with Customize avatar overlaid outside layout flow.

Validation: TypeScript/lint and focused banner tests pass. The client suite's
localhost bind test is blocked by sandbox EPERM; manual device acceptance and
affected-owner review remain pending. See this handoff for exact commands,
the backend sandbox runner, full results and integration risks.
