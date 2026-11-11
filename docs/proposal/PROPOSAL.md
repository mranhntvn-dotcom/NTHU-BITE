# NTHU BITE — Proposal and five-minute video script

Prepared: 29 October 2026. Submission: Week 8, 31 October.

This is a presentation draft for team review, based on `proposal.png` and the
repository's approved direction, including the 29 October Together replacement
with meal-oriented dating, mutual swipes and meal dates. This describes the
approved delivery direction, not a claim that it is integrated or release-ready. A/B/C are the existing role labels; replace them with the
three members' real names before recording. The leader is one of these members.

## Submission requirements

The supplied slide requires a **five-minute proposal video**, worth **5% of the
course grade**. It does not define a separate ten-point grading scale.

| Slide criterion | Weight | Evidence in this proposal |
| --- | --- | --- |
| Clear problem and target user | 1% | Concrete student scenario, primary users and reason to use the app |
| Minimum Viable Product scope | 2% | Observable core journey, semester constraints, optional extras and acceptance gate |
| Balanced task distribution | 1% | Three full-stack owners, review rotation and explicit workload support |
| Timeline | 1% | Dated deliverables for each member, integration gates and mentor check-in evidence |

## Spoken script

Read only the six script blocks when recording. Speaker assignments are suggested;
the time windows include showing the corresponding visual. Rehearse the complete
recording and shorten pauses or transitions if necessary.

The script contains approximately **579 words**: about 4 minutes
38 seconds at 125 words per minute before extra pauses. Rehearse to fit
the required five-minute recording.

### 0:00–0:45 — A: Problem and target users

Hello, we are the team behind NTHU BITE, a campus food and social app. Imagine
an adult NTHU student choosing lunch on a budget, hoping to meet someone, but
unsure where to eat or how to suggest a first date. Food searches, budget planning
and dating often happen in separate conversations. Our primary users are NTHU
students; dating discovery is optional and limited to adults. BITE connects what
to eat, what fits your budget, and who you might share a table with. We will test
these problem assumptions through student feedback.

### 0:45–1:35 — A: Food MVP and technical approach

Our semester MVP has five connected areas: Discover, Planner, Social, Together
and Profile. Discover searches campus dishes by price and dietary labels. Planner
uses Python to recommend affordable meals, save a daily plan and show nutrition
where sourced data exists. Missing values stay clearly marked. The client uses
Expo and React Native; FastAPI handles business logic, SQLite stores data, and
photos stay in protected local storage. The demonstration runs on a local network
without paid cloud services. This keeps the project practical while giving each
member meaningful frontend and Python work.

### 1:35–2:20 — B: Social MVP and realistic boundaries

Accounts and Social provide profiles, food posts and controlled sharing. Together
becomes dating through meals: explicitly enable discovery, browse suitable
profiles, and Like or Pass. Only mutual Likes open a match and chat. Matched
people can propose a canteen and time, accept or suggest a change, and confirm
actual attendance afterward. Python ranks eligible candidates using reciprocal
food preferences, available meal times, budget overlap and dating intention, then
diversifies suggestions. These scores guide browsing; they do not predict love.
Private Social access stays separate, and either person can unmatch or block.

### 2:20–3:00 — B: Balanced responsibilities

We divide work into three full-stack areas. Member A owns food discovery, catalog
data and Python budget planning. Member B owns accounts, profiles, Social and
privacy. Member C owns matching algorithms, swipe flow, chat and meal dates. Each
member delivers screens, APIs, Python logic, tests and a demonstration. B reviews
A, C reviews B, and A reviews C; shared changes also involve affected owners.
A and C support shared integration and privacy testing. We review workload weekly
and pair on blockers so delivery does not depend on one person.

### 3:00–4:15 — C: Individual timeline and mentor checkpoints

By October thirty-first, each member prepares their feature demonstration and
discloses remaining gaps for the proposal. From November first to tenth, A finishes
discovery and saved plans, B finishes account and Social permissions, and C delivers
the mutual-Like, chat and meal-invitation journey. From November eleventh to
seventeenth, A tests budgets and missing nutrition, B tests privacy changes, and
C tests ranking, concurrent swipes, Unmatch and date revisions. From November
eighteenth, we integrate and rehearse for the November twenty-fourth MVP pitch.
After feedback, optional extras require core acceptance first. We target December
thirteenth for feature freeze and December twenty-seventh for the final demo.
At mentor check-ins two and three, each member shows planned versus completed
tasks, tests, blockers and their next dated deliverable using the official dates.

### 4:15–5:00 — C: Acceptance and delivery confidence

Our acceptance journey uses two consenting adults and an unrelated third account:
sign in, discover food, save an affordable plan, share a post, enable discovery,
mutually Like, chat and confirm a meal date. One-sided Likes must not open chat;
outsiders must not read private data; Unmatch must close dating access. We test
ranking properties, concurrent requests, permissions, data preservation and meal
retries. We rehearse on two devices and disclose unverified native behavior.
Small reviewed integrations and a backup video support a semester-end delivery
that all three members can explain and demonstrate.

## Individual delivery plan to show on screen

These are proposed targets for team confirmation, consistent with the existing
roadmap. Dates identify intended deliverables, not completed work. Each member's
deliverable includes implementation, relevant tests and a short demonstration.

| Period / gate | A — Food | B — Accounts and Social | C — Together | Shared evidence / dependency |
| --- | --- | --- | --- | --- |
| 29–31 Oct: proposal | Prepare Discover and Python budget-planning demo; identify catalog/nutrition gaps | Prepare login/profile, controlled post and connection demo | Prepare consent/swipe/match/chat/meal-date demo; disclose implementation and device gaps | Record proposal; list actual acceptance evidence and remaining work. The roadmap's 50% Core MVP target is not a verified current result. |
| 1–10 Nov: core completion | Complete search/filter/no-match cases and saved-day planning; resolve nutrition sources with owner | Complete session/profile, Social audience and connection-permission cases | Complete opt-in discovery, mutual swipes, chat and meal invitation/acceptance | B supplies stable identity/access contracts; A supplies catalog references; C validates cross-module use. Each owns one reviewed full-stack slice. |
| 11–17 Nov: edge cases | Test budget boundaries, unavailable dishes, partial nutrition and saved-plan behavior | Test block/restriction/audience changes and forbidden reads; stabilize shared account dependencies | Test reciprocal ranking, concurrent Likes, privacy, Unmatch and date revisions/attendance | Run joint journey on two clients; A/C assist B's integration/privacy checks. Review open decisions and device gaps. |
| 18–24 Nov: MVP first pitch | Fix Food blockers; rehearse Discover/Planner | Fix account/Social blockers; rehearse account and privacy flow | Fix Together blockers; rehearse mutual matching/chat/meal dates | Freeze new pitch features from 18 Nov; use one reviewed candidate, passing relevant checks, two-device rehearsal and backup video. |
| 25 Nov–6 Dec: feedback | Address planning/data feedback; estimate any Food extra | Address usability/privacy feedback; review extension access rules | Address Together feedback; estimate any pet or achievement candidate | Select at most two small extras only after core acceptance and required contract approvals; defer them if core work remains. |
| 7–13 Dec: proposed feature freeze | Finish selected Food work and regression checks | Finish selected account/Social work and privacy regression | Finish selected Together work and regression checks | Target 13 Dec freeze for new features/contracts/schema; publish remaining limitations. |
| 14–26 Dec: release rehearsal | Validate catalog/plan data and prepare algorithm explanation | Validate fresh login/profile/media permissions and contribution evidence | Validate two-device swipes/chat/date acceptance and denial after Unmatch | Fresh setup, migration checks if applicable, device/network rehearsal, report, backup and two complete practice runs. |
| 27 Dec: final demo | Present food journey and Python planning | Present identity, Social and privacy | Present ranking, mutual matching, chat and meal dates | Demonstrate the same accepted candidate; each explains their own contribution. |

Mentor check-in #2 and #3 dates are absent from the supplied slide and the reviewed
roadmap. Enter the official dates when confirmed. At **each** check-in, every
member brings a planned/actual task list, a runnable slice or explicit blocker,
PR/commit and test evidence, and the next dated deliverable. If behind schedule,
agree a recovery action and support partner; do not report an unverified percentage.

## Acceptance and scope notes for the team

- **One core journey:** login → Discover → budget Planner and saved day → Social
  → opt-in adult dating discovery → mutual Like → chat → proposed/accepted meal date.
  Include profile/avatar handling, clear empty/error states, and denied private
  access for an unrelated third account.
- **Nutrition:** planned nutrition is not recorded intake. Use attributable
  values; missing values must not appear as complete totals or zero. Resolve
  source, serving and retention decisions with owners before acceptance.
- **Together:** follow the approved swipe replacement and meal-date contract.
  Discovery requires fresh consent; reciprocal Likes alone create dating matches.
  Rank in Python with interpretable signals and distinguish heuristic ranking
  from measured outcomes. Meal attendance is self-confirmed, not GPS proof.
  Preserve legacy meals/media/streaks as history; they are not dating consent.
- **Realistic boundary:** one local backend, one database, existing five-tab
  client, controlled demo data and a small campus catalog. Public deployment,
  paid/cloud integrations and AI food recognition are outside this delivery plan.
  Local-first does not mean every multi-user action works offline.
- **Extensions:** shared-pet progression is a discussion candidate with unresolved
  reward/lifecycle rules. Matching/chat/meal dates are now the approved Together
  core; Passport, shared pets and other extras do not prove that core gates pass.
  Historical GPS/camera meals remain stored without becoming the new primary UI.
- **Quality:** check Python unit/API tests and lint, client tests/typecheck/lint,
  reproducible builds, relevant migrations, and physical-device flows. Test
  evidence must identify the candidate; historical handoffs are not fresh results.
- **Course constraint:** keep substantial algorithms and access control in Python;
  the project targets at least 50% Python under the actual I2P grading definition.
  Confirm that definition with the TA rather than claiming file counts prove it.

## Recording and submission preparation

1. Replace A/B/C with confirmed names in the script and timeline; agree the
   workload and the proposed intermediate targets together.
2. Show six visuals matching the script blocks: student scenario, Discover/Planner,
   Social/Together and scope split, ownership table, individual timeline, and
   acceptance journey. Use clearly labeled actual screens or planned mockups.
3. Keep the individual timeline readable; highlight one date range at a time.
   All three members should speak and be able to explain their full-stack work.
4. Use synthetic accounts and permitted images; hide credentials, private content
   and precise location. Rehearse the whole recording to fit five minutes.
5. Confirm mentor dates, course submission details and the TA's Python definition.
   Do not claim measured student demand, native readiness, current 50% completion
   or guaranteed marks without evidence.

## Sources reviewed

- [Assignment slide](proposal.png): five-minute video and four weighted criteria.
- [Decisions](../../DECISIONS.md) and [architecture](../../ARCHITECTURE.md): current stack,
  local deployment, English project language, and policy precedence.
- [Scope](../../PRODUCT_SCOPE.md), [roadmap](../ROADMAP.md),
  [workflow](../../TEAM_WORKFLOW.md) and [ownership](../FEATURE_OWNERSHIP.md): core,
  deadlines, full-stack roles and integration/review gates.
- [Approved Together replacement](../features/TOGETHER-SWIPE-MATCHING.md): mutual
  matching, detailed ranking and meal dates approved on 29 October.
- [Current Account/Together report](../archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md) and
  [23 October meeting draft](../meetings/2026-10-23-account-together.md): local extras,
  unresolved pet rules and remaining acceptance work. Historical validation is
  not presented as rerun evidence.

Older scope/architecture examples describe superseded friendship/manual-check-in
behavior. This proposal follows the 29 October replacement approval and retains
historical evidence separately from the new delivery target.
