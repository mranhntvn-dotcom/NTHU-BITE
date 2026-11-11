# Project progress - 18 October 2026

**Subsequent same-day completion:** This report records the earlier progress
inspection. The later [Account/Together completion handoff](../../handoffs/ACCOUNT-TOGETHER-POLISH.md)
supersedes its Python-lint, missing-OpenAPI and refinement-browser gaps: 203 backend
and 51 client tests, static checks/export, 8 new browser workflow groups, 6 existing
matching/group flows and 11 V2 checks now pass. Full browser HTTP/native acceptance,
Food/nutrition/Planner work and human integration review remain separate.

NTHU BITE has a running local prototype spanning Food, Accounts/Social and Together.
The Accounts/Together reform is implemented substantially beyond the earlier
same-day report, and the local API/database now use revision **0011**. MVP
acceptance is still incomplete: sourced food/nutrition data, Planner correctness,
latest refinement browser/device checks, contract documentation and human
integration review remain outstanding. No current completion percentage is justified.

## Evidence and integration boundary

- Inspected `feature/accounts-together-reform`, HEAD `46b1f79`, with extensive
  existing modified/untracked implementation. These changes are not an accepted
  release or a reviewed integrated commit.
- Local/cached `team/development-baseline` points to `46b1f79`; local/cached main
  remains `2ff1ee4`. No fetch, GitHub PR inspection or remote-settings audit ran.
- This update supersedes the earlier same-day report's schema-startup blocker,
  unfinished-reform assessment and empty-dish count. Current source, aggregate
  database inspection and checks below establish the newer state.
- Only this report and its handoff were edited. Existing implementation, accounts,
  relationships and configuration were preserved. No service was started/restarted,
  saved database migrated, branch switched, commit pushed or merge performed.

## Feature status

| Area | Implemented in the current workspace | Remaining acceptance / limitation |
| --- | --- | --- |
| Foundation | Expo/React Native/TypeScript, FastAPI modular monolith, SQLite, private local media, migrations and launcher | Fresh-clone reproducibility and a reviewed candidate at one commit; no local GitHub workflow directory |
| Accounts/Profile | Username/password, sessions/logout, profile/avatar editing, private accounts, permitted cross-user avatars and Bio pages | Native SecureStore/session lifecycle, permissions and device UI |
| Connections/privacy | Directed approved follows define friendship; private requests, block, directed restrictions and consent-based reconnection | Cross-owner review and multi-device regression; older scope/roadmap descriptions need reconciliation |
| Discover | DB-backed search/filter/sort/pagination and loading/empty/error states | Only six illustrative DEMO dishes locally; no verified real menu/prices |
| Planner | Python budget/balanced/nutrition/calorie/survival options; saved-day CRUD, slots and schedule API/UI | Nutrition sources/servings, missing/partial totals, date/ID/slot consistency and complete UI acceptance |
| Social | Question/Blog/Poll, camera photo/crop, feeds/audiences, likes/comments, authorized author identity links | Physical camera/accessibility/performance checks; broader reporting/moderation/anti-spam remains incomplete |
| Notifications | Persistent in-app activity, read state and unread indicators | Foreground polling; no closed-app OS push in the delivered slice |
| Matching/chat/Bibi | Opt-in matching, consented card sharing, authenticated chat and server-held activities | Native/multi-device acceptance; matching does not grant private Social access |
| Groups/planned meals | Invitations/membership, versioned proposals, individual RSVP/attendance and group streak attribution | Two-device rehearsal and state-transition review; attendance is self-attestation, not GPS proof |
| Historical Together/Memories | Existing V2 venue/confirmation/two-camera-photo path, protected albums, streak/recovery and history preserved | On-site GPS/camera and real multi-day rehearsal; current local legacy mode is explicitly test |
| Latest refinement | Food Passport/stories, persistent preferences/settings, match reveal receipts, Secret Menu, Meal Tickets/consent and Our Table code plus API tests | Browser end-to-end evidence for this refinement is still outstanding; API/schema/OpenAPI and final handoff/checkpoint need completion |

The current approved [reform contract](../../features/SHARED-ACCOUNTS-TOGETHER.md) and
[refinement contract](../../features/ACCOUNT-TOGETHER-POLISH.md) supersede older independent
Friend and future-extension descriptions where applicable. Food Passport is now
implemented work, not merely an unstarted roadmap idea. Physical acceptance is
separate from source, API tests and earlier browser evidence.

## Current local data and service checks

Read-only SQLite aggregates and integrity checks returned:

| Data | Current result |
| --- | --- |
| Schema | `0011` |
| SQLite integrity / foreign keys | `ok` / zero violations |
| Canteens | 3 non-DEMO + 2 DEMO |
| Shops | 2 non-DEMO + 2 DEMO |
| Dishes | 6, all DEMO; zero non-DEMO |
| Nutrition records | 0 |

GET `/api/v1/health` returned `ok`, schema `0011`, confirmation mode `test`.
Expo `/status` returned `packager-status:running`. These are availability checks,
not a full user journey or GPS acceptance. Real venue records do not establish
real menus, prices or nutritional provenance. No private account/media rows were
read for this report.

## Checks actually performed for this update

| Check | Result | Interpretation |
| --- | --- | --- |
| Backend full pytest, disposable DB, no cache | 189 passed, 1 failed; one upstream deprecation warning | Failure was PermissionError writing the 5 MB avatar fixture to the default media directory |
| Isolated failing media test rerun, escalated with separate temporary media/DB | 1 passed; same upstream warning | The failed case passes under writable isolated storage; no clean full-suite rerun is claimed |
| Client `npm.cmd test` | 48 passed, zero skipped | Current client transport/session/contracts |
| Client `npm.cmd run typecheck` | Passed | TypeScript compilation |
| Client `npm.cmd run lint` | Passed | ESLint |
| Backend Ruff over `app tests migrations`, no cache | Failed: 3 findings | Import order in main.py and migrations/env.py; line length in together/experiences.py |
| In-memory current OpenAPI vs stored JSON | 95 vs 83 paths; 12 paths missing from stored JSON | Latest customization/experience routes have not been exported into docs/openapi.json |
| Saved DB read-only aggregates/integrity and live health/Expo status | Passed | Schema/data availability only |
| Scope gate, social against origin/main | Failed across 4072 changed paths | Existing cross-owner work and old main divergence; no exemption/base/policy change |

The full pytest run covers the current 190-test collection, but its combined
result must remain recorded as 189 passing and one permission failure, with the
separate passing rerun identified. See the handoff for command details and initial
invocation errors. No assertions, tests or source were changed to improve results.

Stored `docs/API.md` and `docs/SCHEMA.md` still describe schema `0010`. The missing
OpenAPI routes cover account preferences/Food Passport/story prompts, other users'
Food Passport, conversation story sharing/match receipts, group table/suggestions/
voting, and Meal Tickets/consent. Updating these contracts belongs to the ongoing
refinement, not this reporting-only assignment.

Earlier [implementation evidence](IMPLEMENTATION_REPORT-2026-10-18.md) records 182 backend
passes before the latest refinement, plus successful matching/chat/group, V2,
avatar and Bio browser checks. Those are historical boundaries, not a browser
pass for the newest Passport/Ticket/Table/settings changes.

Not run here: web export, rendered browser end-to-end journeys, script utility
suite, physical iOS/Android, LAN/on-site GPS/camera, native binary builds, fresh
installation, saved-database migration, external-load testing or the TA-defined
Python metric. No current full-MVP or release acceptance is claimed.

## Prioritized unfinished work

1. **A / Food:** import reviewed real menu/prices, document sourcing/update and
   imagery permissions, agree nutrition providers/servings/retention and represent
   unknown or partial totals honestly. Current code only checks date shape, can
   drop mismatched slot IDs and calculates totals from distinct selected dishes;
   reconcile slot multiplicity/selected IDs and totals under an approved contract.
   These are source-inspection findings, not newly executed regression cases.
2. **B/C + integrator:** finish refinement browser QA, resolve the three Ruff
   findings, isolate test media consistently, synchronize schema/API/OpenAPI,
   client contracts, handoff and checkpoint. Review privacy/consent, reconnect,
   notification and migration preservation at the same candidate commit.
3. **Team:** run a complete two-device journey with a third-account rejection:
   login -> Discover -> saved Planner -> Social -> mutual follows -> Together ->
   Memories/streak. Include matching/chat/group/refinement journeys selected for
   the demo, camera permissions, session restart and poor-network/retry checks.
   Rehearse GPS on-site separately from approved dorm test mode and self-attendance.
4. **Leader / reviewers:** choose and review an integrated baseline, reconcile
   stale acceptance documents, assign real owner/reviewer names, verify each
   member's full-stack contribution and confirm the Python grading definition
   with the TA. Prepare Proposal, demo script/video and private backup.
5. **Before wider use:** resolve moderation/reporting/anti-spam and remaining
   shared-memory editing/deletion policy. Widgets, Food Wrapped and cloud/public
   distribution are not established deliveries; avoid expanding these before core
   acceptance. No new scope or policy is approved by this list.

## Milestones

| Deadline | Required evidence | Current assessment |
| --- | --- | --- |
| 31 October, 13 days away | Proposal; target 50% evidenced Core MVP | Functionality exists, but a reviewer-accepted weighted completion score is not established |
| 24 November, 37 days away | Integrated MVP / first pitch | Food/nutrition/Planner correctness, newest refinement QA and device/integration gates remain |
| 27 December, 70 days away | Stable final demo/report/backup | Stabilize the reviewed core and rehearse before selecting further extensions |

The [roadmap](../../ROADMAP.md) defines proposed evidence gates. File, feature and test
counts cannot establish product completion or the course's Python percentage.
See the [report handoff](../../handoffs/PROJECT-PROGRESS-2026-10-18.md) for validation,
scope limits and a prepared PR description.
