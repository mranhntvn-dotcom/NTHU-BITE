# NTHU BITE progress report - 15 October 2026

NTHU BITE has a local prototype for accounts, discovery, budget suggestions, Social, friendship, Together, and streaks. The latest work adds notifications/unread state, avatar positioning, Question/Blog/Poll, and two-camera-photo Together, with backend/web evidence.

There is insufficient evidence for whole-MVP acceptance: physical camera/GPS unverified, food/nutrition data incomplete, scheduling needs work, and changes at reporting time had not become a reviewed commit. Feature/test counts are not a completion percentage.

**Historical inspection scope:** D:/NTHU-BITE, team/development-baseline, HEAD a700d9e plus uncommitted changes. Sources: code, decisions, roadmap, handoffs, local QA reports. This is not a merged-release certification. **Later publication note:** TEAM-PUBLISH-002 subsequently published107e50b and cleared local test/DEMO data; the counts/runtime below describe the earlier report, not current live data.

**Operation at report time:** local schema 0007 with backup/data-preservation checks; old API/port8000 and Expo/8081 detection fixed. App then **stopped at user request**; report did not restart it. GPS temporarily disabled for dorm testing.

## 1. Implemented areas

| Area | Existing result | Acceptance limitation |
| --- | --- | --- |
|Foundation |Expo/React Native/TypeScript, Python FastAPI, SQLite/private media, migrations/launcher |Fresh-clone/same-version demo-device verification |
|Accounts |Username/password registration/login/logout/sessions/authorization |Full phone session/SecureStore lifecycle |
|Profile/avatar |Edit, pan/zoom/rotate/crop/circular preview, replace/remove |Web crop checked; native gestures/output |
|Discover |Search/categories/price/diet/canteen/sort/page/loading/empty/error |Eight DEMO dishes, no verified real menu/prices |
|Planner |Python balanced/budget/nutrition/calories/survival, options/no-match |Nutrition modes depend on data/review |
|Nutrition/schedule |Kcal/macros, day save/read/delete/week/slots |Sources/partial totals/validation/UI end-to-end incomplete |
|Social |Optional-photo Question; 4:5 camera blog; 2-4-option changeable polls/results after vote, likes/comments/audiences/feeds |Native camera/large data; broader moderation undecided |
|Connections |Code/QR/request/accept/reject/cancel/Follow/unfriend/block |Two-phone QR/device acceptance |
|Notifications |All/Unread, individual/read-all, dots, persistent read state |Foreground polling, no closed-app push |
|Together V2 |Canteen/invite/accept/mutual confirmation/one square camera photo each |Dorm web checked, on-site GPS unverified |
|Venues/shops |Xiao Chi Bu/McDonald's, Shuimu/FamilyMart, Fengyun; pre-lock change proposals; once-only own shop |Building radius, not precise stall verification |
|Photo boxes/motion |Side-by-side cards, scroll/open reveal, reduced motion |Device smoothness/gestures/accessibility |
|Streak/recovery |Pair/time/daily/72h/recovery/flame milestones |Logic tested; multi-day/device rehearsal |

Unchanged streak:3 credits/pair/Taiwan day,>=3h spacing; 72h continuity; 2 recoveries/month with existing window. Completion may earn no new point. GPS failures stay pending; approved dorm mode requires two confirmations/photos and permanent test labels, not GPS verification. Avatar allows library selection; new post/Together photos use camera.

## 2. Catalog at report time

Read-only SQLite aggregate inspection:

| Data | Count | Meaning |
| --- | --- | --- |
|Canteens |5:3 real +2 DEMO |Three selected meeting locations |
|GPS areas |3 |Sourced/configured, not field calibrated |
|Shops |2 real |McDonald's/FamilyMart Shuimu; small catalog |
|Dishes |8, all DEMO |No verified real menu/prices |
|dish_nutritions |0 |Dashboard/algorithm code exists without local nutrition data |

Real venues do not imply real menus. Test-fixture nutrition does not become live catalog data. Do not market protein/calories/survival suggestions as verified nutritional recommendations.

## 3. Existing test evidence

Recorded in recent15 October implementation runs, **not all rerun while writing this report**:

| Check | Recorded result | Scope |
| --- | --- | --- |
|Backend pytest |153 passed; 1 Starlette/AnyIO warning |APIs/access/migrations/tickets/polls/notifications/GPS/dorm/streak/concurrency |
|Client Node |42 passed |Transport/auth/session/contracts |
|TypeScript/ESLint/Ruff |Passed |Static checks |
|Script unittest |31 run:30 passed; 1 expected skip |Local tools/launcher/test accounts |
|Launcher after /status fix |2 passed; 1 skip; actual startup exit0 |Running API/Expo detection |
|Web export |Test/local bundles passed |Build, not native acceptance |
|HTTP startup smoke |Passed |Real FastAPI/disposable DB/auth/catalog/planner/profile/logout |
|Three-account web |Passed in-process transport/simulated camera |Questions/blogs/polls/interactions/Friend/notifications/dorm photos/media/shops/avatar/read state |
|Live local HTTP web |Passed |Bundle/login/Together/dorm banner, no page errors |
|Local database |0007 integrity/FK/data preservation passed |Backup before upgrade |

Three-account UI/backend used TestClient/stdin, not full LAN transport. Real HTTP check covered login/Together/dorm banner. Simulated camera/GPS never proves hardware. Later publication's real-HTTP workflow rerun is recorded separately in TEAM-PUBLISH-002.

## 4. Remaining priorities

| Priority | Work and acceptance | Proposed owner |
| --- | --- | --- |
|P1 |Two clients/phones: Friend/invite/camera/history/streak, third-account denial |B+C, A integrates |
|P1 |When ready, restore GPS and test three venues: inside/outside/weak/denied/stale/retry/lock/test provenance |C+A |
|P1 |Sourced food/prices/shops, checked date/maintainer, distinct DEMO |A |
|P1 |Nutrition sources/servings/estimates/partial/full/missing labels |A+leader policy |
|P1 |Valid dates/IDs/consistent meal slots and saved reads |A |
|P1 |Reviewed reproducible V2 commit/PR/fresh clone/migrate/run |Shared/integrator |
|P1 |Proposal/backlog/acceptance/demo/contributions/TA Python metric |Team+leader |
|P2 |Physical UX/large data/crop/mirror/pinch/scroll/reduced motion/fonts/keyboard/permissions/network |B+C |
|P2 |Planner generate/select/save/reopen/replace/delete; partial data matches API |A |
|P2 |Reconcile historical schema/manual/albums and V2 acceptance |Shared |
|P2 |Assign real owners/reviewers, repository CI, inspect remote review/protection |Leader+integrator |

P1 is proposed prioritization, not a claim every row is a severe HTTP-reproduced bug.

Specific inspection findings:

- Direct Pydantic validation accepted 2026-02-31 because only formatting was checked; no DB write.
- dish_ids accepted 2**63 beyond appropriate SQLite ID range; not sent to API, so no HTTP outcome asserted.
- Slots can reference a dish outside dish_ids; route filters mismatches while totals use selected dishes. Needs explicit validation/consistency acceptance.
- Totals sum known values without daily-total completeness metadata; distinguish known subtotal from complete day.
- dish_nutritions stores numbers/DEMO, lacking sufficient source/serving provenance fields. Contract change needs approval.

This report fixed none of these; assign Food tasks with acceptance/tests.

## 5. Decisions and future scope

Nutrition source/serving, schedule/image retention, moderation of others' content, broader avatar readers remain for decision/review. Avatar stays owner-only with initials elsewhere. Preserve V1 completed history/credit; old albums read-only, pending V1 cancel/reinvite.

Closed-app push, widgets, XP/achievements, Passport/Wrapped/Pet, group Together were not implemented here. They need separate scope; AI Food Lens remains excluded. Shared-memory edit/delete and advanced moderation need policy first.

No GitHub Actions workflow existed at inspection. Remote review/branch protection was not checked. A/B/C were roles without enough evidence of assigned names/reviewers.

## 6. Milestones

| Date | Goal | Report assessment |
| --- | --- | --- |
|31 October 2026 |Proposal/target 50% evidenced Core, three full-stack contributions |Code/tests support a demo; acceptance/baseline/contributions/Proposal need finalizing |
|24 November 2026 |Integrated MVP on demo clients/devices |Not yet accepted: devices/LAN/GPS/food/nutrition/scheduling remain |
|27 December 2026 |Stable candidate/demo/report/backup |Finish core, then choose <=1-2 extensions based on feedback/time |

Proposed schedule: baseline/Food validation by 20 October; demo acceptance/Proposal21-31 October; data/devices/LAN/integration before 17 November; fixes/rehearsal18-24 November. These are targets, not achieved outcomes. No completion percentage without approved current criteria/weights. Course >=50% Python is separate and TA-defined, not test/file counts.

## 7. Integration status and references

At report time V2/launcher work included uncommitted/untracked files. Review/commit before teammates clone; workspace is not automatically GitHub. Later107e50b publication supersedes that status, without retroactively changing this report's evidence.

Single-owner gates against origin/main failed due to old baseline/cross-feature/shared changes. Integrator review is needed; do not call them passing or hide differences with a convenient base. Prefer current decisions/V2 contract over11-14 October descriptions.

- [Decisions](../../../DECISIONS.md), [roadmap](../../ROADMAP.md), [ownership](../../FEATURE_OWNERSHIP.md).
- [V2 contract](../../features/SHARED-SOCIAL-TOGETHER-V2.md), [handoff/tests](../../handoffs/SHARED-SOCIAL-TOGETHER-V2.md).
- [Food models](../../../backend/app/modules/food/models.py), [schemas](../../../backend/app/modules/food/schemas.py), [router](../../../backend/app/modules/food/router.py).
- [NutritionSummary](../../../apps/client/src/components/NutritionSummary.tsx), [venue data](../../data/nthu-venues.json), [API](../../API.md), [schema](../../SCHEMA.md).
- Historical local QA paths: .cache/v2-render-1791998136403/social-v2-report.json and .cache/restart-bite-20261015/live-report.json.

Only catalog aggregates/technical evidence are reported; no passwords/tokens/personal locations/photos/accounts.
