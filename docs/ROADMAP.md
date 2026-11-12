# 2026 roadmap -> Proposal -> MVP -> Final

Leader-confirmed deadlines: **31 October Proposal**, **24 November MVP/first pitch**, **27 December final**. The final date was corrected from 27 November to 27 December. The target of 50% before Proposal is recorded; weights and gates below are **management proposals**, not a claim of current 50% completion or the course grading definition.

**Current plan (2026-11-12):** the team is two people, the 24 November pitch is a progress check, and the **feature freeze is 10 December**. BITE Vision is the spearhead. See [DECISIONS.md](../DECISIONS.md#two-person-team-12-10-freeze-and-bite-vision-as-the-spearhead--2026-11-12). Where the A/B/C plan or dates below disagree, that decision wins.

Historical planning baseline: 14 October 2026. Later approved decisions and the Social/Together V2 contract supersede older schema/manual/album assumptions below. In particular, V2 requires two confirmations and two camera photos; GPS failures do not permit a manual fallback, while explicitly labeled temporary dorm mode is separately approved.

## Defining progress

Agree the Core MVP backlog from PRODUCT_SCOPE.md and convert it into Issues with testable acceptance criteria. Credit reviewed/integrated results at an identified commit, not file/tab counts or AI completion claims. Extensions cannot mask a missing core feature. Product progress and the >=50% Python requirement are separate metrics; confirm the Python definition with the TA.

Proposed scoring: ten acceptance packages, ten points each. A package earns points only after every criterion is verified and accepted by a reviewer, with PR/commit/test/log/demo links. The team may split weights in the Issue **before implementation**.

| Package | Owner | Criteria for ten points |
| --- | --- | --- |
| 1. Reproducible baseline | Shared | Fresh clone installs/runs; sample env, migration/DEMO, and smoke at the same commit |
| 2. Accounts | B | Register/login/logout/session and ownership rejection work |
| 3. Discover | A | Search/filter/sort/pagination, validation, loading/empty/error/retry |
| 4. Budget Planner | A | Python returns budget-compliant options or no-match; diet/tags and tests |
| 5. Profile/avatar | B | Edit profile, upload/replace/delete/fallback, private media checks |
| 6. Social posts | B | Create/read/delete photo posts, audiences/feeds, unauthorized rejection |
| 7. Connections | B | Request/accept/reject/cancel, independent Follow, unfriend/block, code/QR |
| 8. Together | C | Accepted Friend, invite/accept/cancel, mutual confirmation, GPS/manual labels under the historical V1 plan, duplicates; apply current V2 contract for acceptance |
| 9. Memories | C | Contributions/reads, participant + current Friend checks, revoked access; apply V2 camera/read-only history rules |
| 10. Streak/recovery | C | 3h/3-per-day/72h, recovery/quota/timezone/concurrency, UI matches server |

Daily nutrition/saved-day plans remain in scope and need explicit acceptance covering provenance, partial totals, and retention before first pitch. A score of100 does not establish MVP completion if other current requirements or integration/device gates remain unmet.

## 14-20 October: normalize the foundation and assign work

- Review existing work to select one baseline; do not have three people extend incompatible feature versions.
- Assign A/B/C, reviewers, and integrator. Configure GitHub Project, branch protection/CI when authorized. Each teammate clones/installs/runs and explains their feature's data flow.
- Audit source/contracts/docs: schema 0006 at the original planning date, API/types, startup checks, local data. Current V2 source requires 0007. Rehearse migrations on test databases; do not silently upgrade real data.
- Resolve blocking OPEN decisions: nutrition sources/servings, missing/partial totals, daily-plan retention, imagery/licenses. Existing code is not approval.
- Separate extraction/cleanup backlog from new features; limit one major active task per person.

## 21-31 October: Proposal and the 50% target

**31 October gate:** at least 50/100 evidenced Core MVP points, one working full-stack contribution from each of A/B/C, a cross-module journey, and Proposal content. Prioritize packages1-4 plus a Together slice. Together still requires a real accepted Friend; the friendship portion of package7 may precede Follow. Do not bypass authorization. If Together does not meet its gate, select another fully accepted package and disclose C's missing work rather than awarding ten points for a partial package.

Proposal content: problem/journey, differentiation, core/extensions, architecture, Python contribution, data/privacy, owners, timeline, demo risks. Include a live demo/video tied to a commit, not only screenshots/mock UI. Do not publish actual progress percentages before checking the baseline.

## 1-17 November: complete core journeys

- A: Discover/Planner and nutrition/day selection under agreed contracts; clear DEMO/limitations, honest partial totals.
- B: Auth/Profile/Social/connections; prioritize audience/block permissions and stable APIs for C. Use separate shared-auth tasks and manage workload.
- C: Together/Memories/Streak; duplicates/concurrency, recovery, revoked access.
- Integrate at least twice weekly. Test native GPS/photos/SecureStore early on selected devices. Do not wait until23 November to try LAN connectivity.

## 18-24 November: stabilize MVP for first pitch

Freeze new pitch features from 18 November; prioritize fixes, integration, rehearsal. MVP gate:

- Current Core acceptance criteria reviewed; no P0/P1 demo blockers.
- One build/commit runs two accounts -> Discover -> Planner -> Social -> Friend -> Together -> Memories -> Streak, with correct rejection for a third account.
- Backend/client checks pass; migration preserves synthetic data; fresh setup works. Known limitations are listed and do not contradict committed acceptance.
- At least two clients/devices on the demo network, with supported platforms explicit. The historical plan suggested labeled manual fallback for unfinished native GPS; current V2 supersedes this: report missing GPS acceptance honestly and use only explicitly approved labeled dorm testing. If native GPS is required by the rubric, it remains a blocker.
- Demo script, synthetic data, database/media backup, backup video.

## 25 November-6 December: select differentiators after feedback

Choose **at most one or two small extensions** based on first-pitch feedback, time, privacy, and demo value, with leader-approved Issues. Prioritize existing strengths: Python budget planning, Together/streak, shared memories. Existing survival mode may qualify after correctness/data review; implemented optimizers are not automatically accepted.

Passport/achievements or a small recap are discussion candidates, not approved scope. AI Food Lens stays out of scope. Do not add AI/cloud/paid integrations without a new decision. Extensions must not delay core fixes.

## 7-13 December: feature freeze

Finish selected extensions. Proposed freeze for contracts/API/schema and new features: **13 December**, adjustable by the leader. Then prioritize polish, accessibility, performance, errors/retry, privacy regression, imagery/data sources.

## 14-26 December: release candidate and rehearsal

Verify fresh install, multiple accounts/devices, restart/login/media/GPS/LAN, migrations, recovery edge cases. Select an identified candidate commit/tag with logs and limitations. Prepare slides/report, contribution/weekly meeting evidence, the TA-defined Python metric, backups/video. Rehearse twice with presenter/operator/troubleshooter roles.

**27 December:** final demo from the accepted candidate. Avoid dependency upgrades, shared-core refactors, and new migrations immediately before presenting.
