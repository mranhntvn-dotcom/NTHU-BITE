# UI-REFRESH Handoff — apple-design frontend and own avatar

**Owner:** Project lead (user)

**AI agent:** Codex; frontend-design and explicitly requested apple-design skills

**Branch / PR / Issue:** Existing feature/mvp-completion; direct assignment;
no GitHub Issue or PR created

**Date:** 2026-10-11

**Status:** Implemented slice ready to review; full task awaiting product choices

## Summary

Implemented white/pastel frontend with platform typography, clear grouping,
instant press feedback and focused modal tasks. Social is a photo feed, Discover
is responsive food discovery/detail, Together has partner/streak/activity context,
Memories is a photo album/detail and Profile has avatar and separate editing.

Own-account avatar supports choose/preview/cancel/save/replace/remove. New images
are sanitized and privately served; replaced/stale identifiers stop working.
Planner now has a Today header, compact generator and selected candidate preview,
with kcal/protein/carbs/fat shown as unavailable because no data source is chosen.
This is not yet a saved daily plan or nutrition aggregation implementation.

## Changed files

- apps/client/src/components/tokens.ts and ui.tsx — white/pastel palette, type,
  accessible shared controls, responsive screen widths, modals and feed skeleton.
- apps/client/app/(tabs) — all five layouts, real existing actions, detail/composer
  navigation, meal activity and profile/own-avatar editor.
- BiteAvatar.tsx, AvatarEditor.tsx — circular preview, initials/load fallback,
  owner avatar UI and authenticated media. BitePhoto.tsx — aspect ratio/full view.
- DishCard.tsx, MemoryAlbum.tsx, NutritionSummary.tsx, BiteIcon.tsx — screen content,
  unavailable-photo/nutrition labels and icon fallback.
- apps/client/src/api/types.ts/client.ts and auth/session.ts — nullable avatar,
  avatar transport, header-authenticated media and guarded profile state updates.
- backend/app/modules/auth — Avatar model/input, own profile serialization,
  upload/remove/image endpoints and transaction/file cleanup.
- backend/migrations/versions/v0004_avatars.py, app/main.py and Food importer —
  additive avatar table, head version and compatible import revision checks.
- backend/tests/test_avatar.py, test_auth.py; client tests/media.test.mjs and
  session.test.mjs — media/ownership/concurrency/rollback and session regression.
- scripts/run-local.ps1, create_test_account.py, database_check.py and script fixture
  — revision 0004 compatibility. Login health check updated to 0004.
- scripts/web_smoke.py and client/e2e — separate single-account visual boundary,
  existing full workflows adapted to modal controls, isolated web test export.
- DESIGN_SYSTEM.md, DECISIONS.md and docs API/schema/run/status/resume/approval/
  manual-test/verification/spec/index — actual delivered scope and pending choices.
- docs/checkpoints/ui-refresh-database.json — saved-data preservation evidence;
  docs/PR_UI_REFRESH.md — prepared review description.

## API / schema / shared-contract impact

Medium additive visual/own-avatar slice, necessary to the leader's implementation
request; affected owners must review before integration. Details are in
docs/features/UI-REFRESH-IMPLEMENTATION.md and docs/API.md.

Profile adds nullable avatar_path. POST/DELETE /auth/me/avatar return Profile;
GET /auth/avatars/{version}/image serves the current owner's sanitized JPEG.
Image requests use bearer headers, never token URLs. Mutations serialize before
reading avatar state. A failed commit cleans up the new file and retains the old.
Version changes and post-commit cleanup invalidate replaced/removed images.

0004 adds only avatars, preserving every existing table/row. Saved SQLite was
backed up under ignored .local/backups then upgraded and checked. No reset,
downgrade of saved data, dependency addition, auth/session policy change, shared
Social visibility change, precision-location exposure, push or merge occurred.

## Actual tests and results

- Backend pytest with unique workspace basetemp — **113 passed**, one existing
  Starlette/AnyIO deprecation warning. Includes avatar invalid/extra identity,
  nonowner denial, stripped metadata, persistence/stale paths, idempotent removal,
  rollback cleanup, concurrent replacement and missing-file 404; existing migration
  preservation, auth/Food/Social/Together/streak tests passed.
- Scoped Ruff --no-cache — passed for backend and affected Python scripts.
- npm.cmd test — **37 passed**, including avatar bearer transport, profile state
  persistence boundary and a late response after account clear.
- npm.cmd run typecheck and lint — passed.
- Normal and separate test web exports — passed. Final cache-clean URL validation
  is recorded separately in the verification journal; see known issue below.
- Real HTTP startup smoke — passed on disposable FastAPI/SQLite.
- Script suite — **20 passed, 1 skipped**, after authorized rerun outside sandbox.
- OpenAPI export, saved DB integrity/foreign keys/row preservation and Windows
  launcher -CheckOnly — passed.
- Single-account rendered Edge review — passed at 320/390/1280px: plan preview,
  private photo post/full view, own-avatar upload and Profile edit. Synthetic
  screenshots in .cache/web-screenshots/apple-*.png were inspected.
- Full multi-account browser suite — **unverified**: API requests were denied with
  ERR_NETWORK_ACCESS_DENIED in sandbox and in an authorized outside-sandbox run.
- Physical iOS/Android, true GPS, SecureStore, hardware keyboard/safe areas,
  screen reader, 200% native font scaling and release performance — **not run**.
- Final documentation links/whitespace checks — results in the verification record.
  Passed: git diff --check; 16 UTF-8 documents and 46 local links; seven checkpoint
  tests after updating the recovery manifest/generator. Normal/test bundle URL
  inspection passed after cache-clean exports.

## Failures encountered and fixes

The first visual review found a web image onLoad event without nativeEvent.source;
Image.getSize now determines ratio and the review passed. The new session fixture
initially cleared auth before the avatar request began; it now synchronizes the
transport so it exercises an actual late response. No assertion was discarded.
Ruff import/line-length failures were fixed. Cache/temp/socket/DB sandbox denials
were reported and retried only through the approval mechanism; no port or browser
security setting was changed. Workspace basetemp removes the old pytest temp-dir
cleanup issue from final runs.

Expo transform cache reused the test 8765 URL in a normal export despite its
localhost:8000 .env. Test export now uses --clear; documented normal export also
uses --clear when switching environments. The final normal artifact must point
to localhost:8000, and artifacts/web to 127.0.0.1:8765. Package/build configuration
was not changed; bundle URL inspection is part of this slice's final validation.

## Known problems / incomplete criteria

Three async product questions remain unanswered:

1. Avatar readers: owner plus accepted Together partners, or owner-only. The
   common own-avatar core is delivered; partner paths/reads are not enabled.
2. DEMO nutrition/local illustrations versus unknown/placeholder-only until
   verified data exists. No numeric fixtures/provider/asset rights are invented.
3. One private saved plan per Taiwan date with owner-controlled history, versus
   today-only retention. No saved-day API/schema or retention behavior is chosen.

Daily-plan selection/persistence/date switching, server nutrient aggregation,
per-meal/source/coverage data and approved dish imagery are not implemented.
Planner remains a labeled candidate preview with unavailable metric values.
Full Together/Memories visual changes need multi-account rendered review when
local browser requests work; real devices/native GPS remain outstanding.

## Integration and next steps

Keep all staged/unstaged work and this branch. Read the pending question replies;
sandbox execution approvals are not product decisions. Complete nutrition/plan/
partner-avatar contracts only after the relevant answer, then update OpenAPI/
types, preserve saved data through migrations and add boundary tests.
Run npm.cmd run export:web -- --clear when exporting the normal app after tests.
Existing backend DB is 0004; use the normal run-local launcher from RUNNING.md.
No full refresh completion or human design acceptance is claimed.

## Security/privacy notes

Private own-post Social, participant-only Memories and Together policies remain.
Avatar files use generated keys, image signature/pixel/body limits and metadata
stripping. Nonowners receive 404; identity comes from the token. Reads load bounded
image bytes before response so concurrent replace/remove cannot break streaming.
Client late avatar responses cannot restore a cleared account; persisted token
storage contains no profile/password/media. All screenshot/test accounts and
photos are disposable fixtures; saved real media was not used for tests.
