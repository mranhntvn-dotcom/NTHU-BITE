# NTHU BITE - project status on 2026-10-11

Historical checkpoint requested after interrupting Integration Cycle. **Core MVP flows and separate branch QA exist, but no accepted integrated candidate; not demo-ready.** No percentage because product/device acceptance criteria were incomplete. Later approved decisions/publications supersede the implementation state below.

## Implemented/evidenced at checkpoint

| Area | Result |
| --- | --- |
|Foundation |Expo/React Native/TypeScript, FastAPI, SQLite, five tabs, local DEMO |
|Auth/Profile |Register/login/logout/profile/avatar; approved Lead health fix0004->0005 |
|Discover |Search/canteen/diet/tag/price/sort/page/empty/error/retry; invalid-price fix technically accepted |
|Planner |Budget suggestions/preview, server totals; UI explicitly unsaved/nutrition unavailable |
|Social |Photo/dish references, Private/Friends/Community, code/QR/accepted requests, independent Follow, unfriend/block/unblock/image authorization |
|Together/Memories/Streak |Invite/accept/mutual GPS/manual confirmation, history/photos/credit, multi-account/revocation evidence |

Social was **provisionally accepted**, not whole-product acceptance. Full Food M2A was not technically accepted.

## Checks actually run in that session

- Food127 backend+40 client tests; Social121 backend+39 client tests passed.
- Both branches' Ruff/typecheck/lint passed. After Auth fix, Lead reran39 client tests/typecheck/lint/new web export: passed.
- Discover widths 320/390/1024:24 baseline groups; 24 invalid-price cases; 9 stale/rapid-change/retry groups passed.
- Ten independent API groups: combined filters/price boundaries/page ties/count/no-match/default compatibility passed.
- Final ic-auth-56331565 export:21 Auth browser groups and 11 Social browser groups passed, including Profile/avatar/audiences/Friend/Follow/block/page/focus/responsive.
- Seven earlier multi-account journeys passed: Login->Discover, Discover->Planner/Social, Friends->feed, Follow->lists/own Profile, Together->Memories/streak/revocation. **All seven were not rerun on the final export after harness asset-path repair.**
- Actual migration head0005, one0001->0005 chain, identical migration files across branches. Empty/0004/unknown databases rejected startup;0005 accepted. Synthetic0004->0005 rehearsal preserved user.

Retained QA failures: corrected label/status assertions;266-character font path made Windows return HTML rather than font; final export longest path227 and readable fonts. One hung shutdown was stopped by verified harness PID; added3s graceful timeout, later pass stopped itself. No Windows config/dependency changes.

## Remaining work at checkpoint

| Priority | Work | Owner/condition |
| --- | --- | --- |
|P0 |Reviewed Food+Social+Auth candidate |Codex integration preserves two branches, reviews contracts, creates third candidate, full QA |
|P0 |Saved demo DB0004 versus required0005 |Read-only confirmed; backup/copy rehearsal/separate approval before real upgrade |
|P0 |Food frontend/backend/types alignment |Old Social backend ignored min_price/tag/sort; min3000 returned 8 instead of0; do not mix versions |
|P1 |Complete Food M2A |AGY retains/adds durable acceptance tests, handoff, integrated-candidate checks; Lead independent QA exists |
|P1 |Rerun seven journeys on final export/candidate |Codex QA, separate DB/media/process, multiple accounts |
|P1 |Final Social/device acceptance |iOS/Android/real QR/SecureStore/avatar restart/login/two-device GPS/LAN |
|P2 |Food image rights |Assets/license/provenance or honest placeholders/DEMO |
|P2 |Nutrition sources/missing |Sources/serving/reviewer, null unknown/partial totals |
|P2 |Daily planning/retention |Then preview-only; agree owner/Taiwan dates/snapshots/replace/delete/retention before API/schema |
|Demo |Rehearsal/backup |One version/LAN/data backup/video/human acceptance |

AGY had exhausted quota; no reset evidence. Do not retry/spawn a replacement in that paused workflow. Food continuation handoff updated; independent QA could continue. No other-user profile route: Follow->Profile checks meant Following lists and own Profile. Broader avatars/memory edit-delete/moderation/public release/likes-comments/widgets/push/Food Lens were not implicitly approved at this checkpoint. TA confirmation of >=50% Python remained needed. Later V2 explicitly approved some of these, as recorded in DECISIONS.

## Git/data/resume state at checkpoint

- Food: D:/NTHU-BITE, feature/food-discovery-sorting, HEAD c9ceeb9.
- Lead: D:/NTHU-BITE/.local/worktrees/lead-social, feature/lead-social-coordination, HEAD c9ceeb9.
- Both dirty; Auth fix only in Lead, Food login still0004. No merge/push/stash/reset/clean or overwriting work.
- No migration/real DB/media edits. A checkpoint is not a commit/remote backup. Lead docs/harness remained uncommitted.
- After interruption no QA listeners on 8765/8766/8767/8768; other demo services unchanged.

**Proposed next milestone: INTEGRATION-M1, reviewed integrated demo candidate.** Read handoffs/plan, review Food shared contracts before assembly, then separately approve real DB work. Do not implement nutrition/saved-day/imagery while policy remains OPEN.

Historical detailed Lead paths:

- .local/worktrees/lead-social/docs/handoffs/INTEGRATION-CYCLE-001.md
- .local/worktrees/lead-social/docs/coordination/INTEGRATION-PREPARATION-001.md
- .local/worktrees/lead-social/docs/coordination/AUTH-HEALTH-DIAGNOSIS-001.md
- .local/worktrees/lead-social/docs/coordination/PRODUCT-DECISIONS-001.md
- .local/worktrees/lead-social/docs/PR_INTEGRATION_CYCLE_001.md

Final evidence: Lead .cache/social-completion/f06654912a234cceb29d4724fc0eac23/ (Auth21),851db2393bdf4410a66fcf59ed393d5b/ (Social11), .cache/integration-cycle/export-56331565fd844eb6a032f8c1b7e35281/ (final export). Earlier independent evidence/failures remain in handoffs; local test cache/DB/media retained then, not committed.
