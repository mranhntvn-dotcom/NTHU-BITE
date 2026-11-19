# Task authorization and pending owner decisions

## TEAM-PUBLISH-001 — 2026-10-14

The leader explicitly requests GitHub push and teammate clone/development
instructions. Commit/push of the current snapshot on team/development-baseline
is authorized; this supersedes the prior no-push limit for this publication only.
No main merge, force push, release or public deployment. The source snapshot
includes existing Food/Auth changes and TEAMWORK-SETUP materials for review.
Fresh onboarding exposed the catalog importer's stale revision allowlist;
accepting 0006 and a migration/import regression test are included to make the
documented fresh-clone path work. Existing product/privacy OPEN stays unresolved.

## TEAMWORK-SETUP — 2026-10-14

Direct assignment authorizes repository hygiene, teamwork documentation, explicit
feature/shared file boundaries and local scope-check tooling for three developers
with individual AI assistants. The leader corrected final to 2026-12-27; 2026-10-31
Proposal targets 50%, and 2026-11-24 requires MVP. Acceptance weights and the
refactor sequence remain proposals, not evidence of completion or product-policy
approval. Cache is removed from the index only; local files are retained.
Shared runtime/API/schema extraction, CI/remote settings, real account data,
existing OPEN decisions, public deployment and Git history rewriting are outside
this implementation. See root DECISIONS.md, docs/REPOSITORY_CLEANUP.md and
docs/FEATURE_OWNERSHIP.md. Existing dirty work is preserved; no branch switch,
commit, push or merge is performed by this task.

## AUTH-USERNAME authorization — 2026-10-11

The leader explicitly requests username/password registration and login, with
no email or display-name input required in either form. This authorizes the
Medium-impact Auth request/Profile contract, client forms/types, supporting
tests/tooling and documentation changes. Existing hashing/session/ownership
rules remain binding. Legacy users retain their identifier/password/ID; the
existing SQLite column is mapped as username without a migration. Continue
using the already running private snapshot; no original saved-data migration
or external auth provider is authorized or needed by this request.

## FRIENDS-SOCIAL authorization — 2026-10-11

The leader explicitly approved reciprocal Friend by personal code/QR, recipient
acceptance, unfriend/block; Private/Friends/Community audiences; Community for
every signed-in BITE account without NTHU verification. Their later instruction
adds independent one-way Follow for reading posts, with Eat Together and Shared
Memories requiring Friend. Direct assignment covers additive relationships,
post visibility migration/APIs/client, and cross-module authorization changes.
Audience expansion and current friendship on historical album access are High
privacy impact. Latest approval supersedes earlier own-only Social/participant-
only album reader wording. Data remains retained when access is revoked.

See [FRIENDS-SOCIAL.md](features/FRIENDS-SOCIAL.md) and root DECISIONS.md.
Small qrcode 8.2 dependency implements the explicitly selected personal QR using
existing Pillow, with no frontend dependency or external code-sharing service.
Moderation workflow, broader avatar readers, shared memory editing/deletion,
nutrition/day retention and public deployment remain outside this approval.
The strategy document contains proposals, not approvals to contact groups,
publish, add analytics, change food data or implement all future features.

## Instagram refinement authorization - 2026-10-11

The leader explicitly rejects green and requests Instagram styling throughout
frontend. This authorizes Medium-impact shared visual tokens/components and
navigation presentation changes in [UI-INSTAGRAM.md](features/UI-INSTAGRAM.md).
The prior apple-design instruction remains compatible with immediate feedback,
platform type and reduced motion; the user's latest appearance takes priority.
No API/schema, audience or nutrition/plan policy change is authorized by this
visual request. Review before integration; no push/merge/publication.

## Implementation assignment — UI-REFRESH

The leader then requested implementing the updated requirements, followed by
an explicit instruction to use apple-design for frontend. Shared visual changes
and the additive own-avatar API/table are necessary to that authorized task and
classified Medium; affected owners review before integration. Exact behavior is
recorded in [UI-REFRESH-IMPLEMENTATION.md](features/UI-REFRESH-IMPLEMENTATION.md).
The own-avatar slice is common to both pending reader options; partner reads
remain disabled until that policy is chosen. Async questions for avatar audience,
nutrition/illustration fixtures and daily-plan retention remain unanswered.
Sandbox command approvals do not resolve product questions.

## Requirements refresh authorization — 2026-10-11

The leader directly requested updating project requirements to use white with
pastel green/red/purple, Social inspired by Instagram Home, Discover by
ShopeeFood, Planner by MyFitnessPal, and Together/Memories by Locket + Strava.
Profile avatar and nutrition for a selected day's Planner plan are new required
features. This authorizes revising the original planning documents, superseding
the earlier preservation-only instruction for these requested requirements.

This task changes documentation. Detailed target behavior, work items and
acceptance checks are in [UI-REFRESH.md](features/UI-REFRESH.md). It does not claim
implementation, exact color-token approval or resolved API/schema designs.
See root [DECISIONS.md](../DECISIONS.md) for avatar reader scope, nutrition
sources/servings, daily-plan persistence and catalog imagery review decisions.
Existing Social privacy, Together/streak rules and Memories access remain binding;
human review is still required before integration.

Direct instructions from the user authorize building local infrastructure,
FastAPI/SQLite/auth/catalog/planner, Expo integration, shared components and
five-tab navigation. The user explicitly waived GitHub setup and requested no
deployment/merge, no original documentation replacement, and durable checkpoints.
This is a direct LOCAL-MVP assignment; no Git branch or GitHub Issue was invented.

User additionally authorized autonomous routine implementation and required
approval blockers to be documented while continuing independent safe tasks.
Routine default libraries follow TECH_STACK recommendations; full installation
and runtime compatibility are not yet verified.

The user additionally assigned the registration/web-access fix and requested a
test account with highest permissions. The implementation preserves the current
single authenticated-user permission model. A clarification was sent about
additional administrator capabilities; no answer has been received. No new role,
elevation mechanism or ownership bypass is assumed. Account provisioning is a
local developer tool using the existing approved API, not a new public endpoint.

The following table is HISTORICAL. The 2026-10-10 approvals below supersede resolved rows:

| Decision | Proposal / current behavior | Evidence/status |
| --- | --- | --- |
| Exact palette/icons | Previously proposed white #FFFFFF, near-black #17211D, green #E3F3E8, coral #FBE5DF, purple #EEE8FA, Expo icons | No answer received. UI uses platform defaults and no new icon set. |
| Exact food records | Supplied verified data or opt-in explicitly synthetic demo | No data/answer received. Actual DB empty; no demo seed. |
| Social policies | Visibility, feed ordering, relationships, moderation | OPEN in DECISIONS.md. Tab explicitly unavailable. |
| Together policies | GPS thresholds/lifecycle, memory ownership, recovery semantics | OPEN in DECISIONS.md. Tab explicitly unavailable. |
| Coursework Python metric | TA definition/measurement | Not verified. No rubric compliance claim. |

No statement in this file implies a different-member PR review or owner approval
of a pending product decision. Preserve original root DECISIONS.md.


## Latest checkpoint authority — MVP-COMPLETION

Root DECISIONS.md already records project-leader approval dated 2026-10-10 for:
explicit labeled synthetic demo, shared UI tokens/icons, private own-post Social,
Together mutual confirmation/no expiry/cancel/one active pair, GPS thresholds and
recovery semantics. docs/features/MVP-COMPLETION.md records participant-viewable
append-only memory contributions. These saved approvals were read during resume;
this file does not infer new approval from elapsed time or recommended answers.

This resume preserves feature/mvp-completion and implements that approved scope.
Broad Social sharing/moderation, shared memory editing/deletion, admin roles and
the TA's Python grading definition remain pending. Human review before merge
remains mandatory. The user explicitly requested no automatic push or merge.

## English language and teammate onboarding — 2026-10-15

The leader directly requests an English Antigravity/Social guide first, translation
and normalization of all project documentation into English, and a GitHub push.
English is required for maintained documentation and app interface text across
features, including accessibility labels, errors and server-generated messages.
This authorizes the coordinated documentation/rules and existing-copy translations
in SHARED-ENGLISH-DOCS, their validation, commit and push to the existing
`team/development-baseline` review branch. Preserve user content, verified proper
names, source URLs, API identifiers and historical evidence. No API/schema/auth
behavior change, main merge or public deployment is authorized. See
[the handoff](handoffs/SHARED-ENGLISH-DOCS.md).

## Current snapshot publication and local cleanup — 2026-10-15

Direct leader instruction (English translation): “push the project to GitHub and
remove unnecessary caches and the data I used for testing”. Publish the current source/documentation snapshot on
`team/development-baseline` after checks. Clear local test user/activity/media
and DEMO catalog with a private recovery backup; retain sourced venues/shops,
configuration, installed dependencies and unrelated worktrees. Delete disposable
caches/build artifacts and exclude all local data/backups/secrets from Git.
No merge, force push or public deployment is authorized. Actual execution is
recorded in [TEAM-PUBLISH-002](handoffs/TEAM-PUBLISH-002.md).
