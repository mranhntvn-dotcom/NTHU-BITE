# TOGETHER-SWIPE-MATCHING Handoff — dating through shared meals

**Owner:** Together with coordinated Accounts/Social and shared integration review  
**AI agent used:** Codex  
**Branch / PR / Issue:** feature/accounts-together-reform; direct assignment, no Issue supplied  
**Date:** 2026-10-29  
**Status:** Implemented and verified on disposable data; ready for human review

**Owner scope / base commit:** Existing mixed workspace at
46b1f797614ab04d966f4d207de28013ec5ea970 retained.  
**Approval:** The user approves the reviewed replacement and adds structured meal
dates and substantial matching algorithms; [contract](../features/TOGETHER-SWIPE-MATCHING.md)
and [decision register](../../DECISIONS.md) record the direct authorization.
No push, merge, deployment or saved-database migration was performed.

## Summary

Replace the Together surface with Browse, Matches and Messages. Dating discovery
requires explicit consent, including for saved matching profiles. Like/Pass is
persistent; only reciprocal Likes create dating chat, and multiple matches are
allowed. Matching-only Unmatch closes the conversation and cancels upcoming dates
without removing Social follows or groups. Preserve legacy data and retire automatic
queue writes with 410. Reuse existing meal proposal/revision/RSVP/attendance flows
for structured dates in dating chat; hide Bibi and legacy Together controls there.

Python ranking combines bounded-IDF canonical food vectors, reciprocal preference
coverage, sparse-evidence confidence, optional weekly availability/TWD budget/dating
intention and diversity reranking. It does not analyze attractiveness, private chat,
incoming Likes or GPS. Versioned weights and limitations are documented; no measured
romantic-outcome or fairness claim is made.

Update the five-minute proposal to reflect the new approved core. Its six spoken
blocks total approximately 579 words; timing still needs rehearsal and real names.

## Files changed in this task

Existing files already contained unrelated changes; the list describes this task's
contribution, not ownership of their entire Git diff.

- backend/app/modules/together/ranking.py: explainable compatibility and diversity.
- backend/app/modules/together/swiping.py: discovery/settings, candidate snapshots,
  reciprocal swipes, paged matches and participant-only Unmatch.
- backend/app/modules/together/community_models.py: four additive dating tables.
- backend/app/modules/together/matching.py: retire automatic queue writes; live
  pre-match photo authorization and deny photos after Unmatch, including Social-chat reuse.
- backend/app/modules/together/community.py, community_schemas.py: expose nullable
  swipe_match_id on authorized conversations.
- backend/app/modules/together/interface.py: invalidate pending Likes on block/restriction;
  preserve denial for a closed dating conversation despite later mutual follows.
- backend/app/main.py: register swipe routes; expect schema 0012.
- backend/migrations/versions/v0012_swipe_matching.py: forward-only tables,
  uniqueness/check/FK constraints; no rewrite or inference of old consent.
- backend/app/modules/food/import_catalog.py: allow known schema 0012 only;
  no catalog API, ranking or food-feature behavior change.
- apps/client/app/(tabs)/together.tsx and src/components/SwipeTogether.tsx:
  replacement screen, private settings, gesture/buttons, lists, receipt-aware introduction.
- apps/client/src/components/TogetherHub.tsx: preserve its export as a wrapper.
- apps/client/src/components/MatchingSetup.tsx: explain pre-match consent accurately.
- apps/client/src/components/MatchMoment.tsx: dating copy without legacy Bibi illustration.
- apps/client/app/chat.tsx: dating-only Unmatch/Block, meal-date entry, hide old
  Bibi/recovery controls; preserve ordinary/group chat features and draft recovery.
- apps/client/src/api/together.ts, client.ts: compatible typed dating integration.
- apps/client/app/login.tsx: health expectation 0012; authentication rules unchanged.
- scripts/migrate_local.py, database_check.py, run-local.ps1, create_test_account.py:
  schema-0012 readiness/backup checks; no saved database was opened by these helpers.
- scripts/seed_matching_demo.py: retire automatic queue/watch options; no seed executed.
- backend/tests/test_swipe_matching.py, test_swipe_migration.py: privacy,
  concurrency, meal dates, ranking and populated-0011 preservation cases.
- backend/tests/test_accounts_together_reform.py, test_account_experiences.py,
  test_avatar.py: replace retired queue setup/expectations with explicit Likes;
  keep chat/meal/private-avatar regressions.
- backend/tests/test_migrations.py, scripts/test_test_account.py: schema expectation.
- apps/client/tests/accounts-together.test.mjs: cursor/settings/retry-key contract.
- apps/client/e2e/swipe-matching.mjs: real rendered two/three-account workflows,
  actual pointer swipe and small-screen overflow checks.
- apps/client/e2e/in-process-transport.mjs: optional BITE_TEST_PYTHON interpreter
  override, preserving the existing default for teammates.
- DECISIONS.md, docs/API.md, SCHEMA.md, openapi.json, PROPOSAL.md, the contract and
  this handoff: approved scope, current contracts, proposal and actual evidence.

## API / schema / data impact

Schema 0012 adds matching_discovery, matching_swipes, matching_swipe_pairs and
matching_candidate_decks. Directed decisions and unordered pair constraints plus
SQLite write serialization prevent duplicate matches. No per-user slot limit in
the new flow; old slot/queue tables remain historical. Existing active automatic
connections do not appear as new mutual-Like matches. Saved profiles remain hidden
until new explicit consent. No original migration, account or photo was deleted.

Five new OpenAPI paths (seven operations), bringing the exported total to 100.
Conversation responses add nullable swipe_match_id. Automatic queue POST returns
410; profile/catalog/chat/meal endpoints and legacy queue read/cleanup remain.
Known candidate photo URLs require current consent/eligibility or an active actual
match. A separate Social chat never grants a closed dating photo back.

Private optional discovery settings: weekly Taiwan meal slots 0–20, per-meal TWD
budget interval and open/long_term/casual intention. Candidate responses exclude
these settings, birth date, private filters and incoming Likes. Match/Unmatch
never imply Social follows or access to private avatars/posts.

## Actual validation

Environment: exact repository Python 3.13.15 and Node 24.20.0 downloaded to /tmp;
existing Python requirements installed into a temporary venv. No dependency/lockfile
change. Browser uses temporary Playwright Chromium. All test accounts, databases
and images are synthetic. Some tests need execution outside the sandbox for its
otherwise denied local socket/socketpair operations.

- Backend full suite: **219 passed**, one upstream Starlette/AnyIO deprecation
  warning. From backend: DATABASE_URL=sqlite:///:memory:
  /tmp/nthu-bite-swipe-py313/bin/python -B -m pytest -q -p no:cacheprovider --tb=short.
- Focused matching/reform/experience suite: **54 passed** before the later
  populated-0011 migration case; final full run includes that case and avatar fix.
- Client tests: **52 passed**, zero skips, using Node --test --test-isolation=none
  tests/*.test.mjs. The real localhost HTTP test also passed outside the sandbox.
- TypeScript typecheck and ESLint over app/src: passed on the final source.
- Ruff over backend app/tests/migrations and affected Python helpers: passed.
- Compiled Expo web export: passed. Output is ignored at apps/client/artifacts/web.
- Rendered browser: **six workflow groups passed, zero page errors**, including
  consent/settings, one-sided Like, mutual match, real chat, meal invitation and
  acceptance, Unmatch/outsider denial and a real horizontal pointer Pass gesture.
  Checked horizontal page overflow at 320, 390 and 1280 pixels; none found.
  Captured and visually inspected browse and confirmed-meal screenshots.
- Browser transport: actual FastAPI TestClient/SQLite through stdio; no fabricated
  successful API responses. This is not full TCP/HTTP/CORS browser acceptance.
- Script unittest discovery: **31 tests, OK with 3 skips** (platform-dependent
  checks). Printed failed-command examples are fixtures, not suite failures.
- OpenAPI generated from the current app: **100 paths**; exact equality checked
  against docs/openapi.json without starting or migrating saved services.
- Together scope gate against origin/main: **failed**, 4,132 changed paths,
  4,109 blocked across the already broad mixed branch/workspace. Full report:
  .cache/swipe-matching-scope.txt. No base, ownership policy or exemptions altered.
- Documentation UTF-8/newlines/relative links and exact OpenAPI equality: passed.
  Nine new source/task files also passed explicit newline/whitespace checks.
  Git's default diff whitespace check flags the preserved Windows CRLF endings;
  the equivalent check with cr-at-eol added to blank-at-eol, blank-at-eof and
  space-before-tab passed. No Git configuration or unrelated file was changed.

Evidence: .cache/swipe-matching-web/result.json, browse.png and meal-date.png.
These ignored artifacts contain synthetic test content only.

## Intermediate failures and fixes

- System Python 3.14 is incompatible with the pinned SQLAlchemy version; use the
  repository's exact 3.13.15 in a temporary venv instead of changing dependencies.
- Sandbox socket restrictions blocked TestClient and the client HTTP test;
  authorized execution outside the sandbox resolved them.
- Initial candidate tests exposed a missing explicit Discovery join condition;
  corrected the join and reran the focused and complete suites.
- The first full suite had 217 passes and one old avatar test using retired queue
  POST. Its setup now supplies discovery consent and actual reciprocal Likes;
  private-avatar denial assertions remain intact. Final full suite passes 219.
- Browser QA corrected an unnecessary refresh locator and exposed a duplicate
  introduction sheet blocking chat. Acknowledge the existing receipt when leaving
  the new match sheet, respect celebration preferences, and keep retry errors local.
  Final browser acceptance passes; no force-click bypass was used.

## Remaining limitations / integration notes

- Native iOS/Android release-device gesture, screen reader, keyboard, safe-area
  and slow-device interruption/velocity checks were not run.
- No TCP/HTTP/CORS browser acceptance or public deployment was run here.
- No measured student dating/ranking quality or fairness evidence; collect
  consented feedback and tune the documented version rather than claiming success.
- Saved database remains at its prior revision. Coordinate a private backup and
  run the updated migration helper before restarting this code against saved data.
  Disposable fresh/upgrade tests are not a saved-data rollout.
- Older browser scripts target the superseded Together Friends/Groups/queue UI;
  they were not presented as acceptance of the replacement. Use the new workflow
  for this slice; broader legacy browser migration remains a separate test-maintenance
  follow-up if those scripts are to be retained as executable acceptance targets.
- The existing broad branch/workspace still requires human cross-owner review
  and an identified integrated commit. No Issue was marked Done or PR published.
- Replace A/B/C with confirmed names in the proposal, confirm mentor dates and TA
  Python-percentage definition, and rehearse the 579-word recording to five minutes.

## Security/privacy notes

All operations use server-authenticated identity and current eligibility/membership.
One-sided Likes are never listed or notified. Paused discovery revokes pre-match
access; Unmatch denies dated chat/photo URLs and cancels future proposals without
Social relationship mutation. No private user database/media, credentials or precise
locations were read or committed. No new cloud service, paid API or infrastructure.

## Prepared PR description

**Title:** Replace Together with mutual dating matches and structured meal dates

Replace automatic queue pairing and the old Together surface with explicit opt-in
adult dating discovery, Like/Pass, multiple reciprocal matches and text chat.
Add interpretable Python meal-compatibility/diversity ranking, private optional
schedule/budget/intention settings and meal-date proposal/acceptance using existing
RSVP/attendance logic. Unmatch closes dating access without Social side effects.
Add schema 0012 without deleting or converting legacy consent/data, synchronize
contracts/OpenAPI and update the proposal's approved delivery journey.

Validation: 219 backend and 52 client tests passed; typecheck, ESLint, Ruff and web
export passed; six rendered browser workflows passed with no page errors; utility
suite OK (31 tests, 3 skips). Native-device, HTTP/CORS browser acceptance, empirical
ranking evaluation and saved-data rollout remain outstanding. Mixed-branch scope
check fails openly and still requires cross-owner integration review.
