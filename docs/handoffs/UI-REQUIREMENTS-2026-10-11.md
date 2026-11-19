# UI-REQUIREMENTS-2026-10-11 Handoff — Design and feature requirements

**Owner:** Project lead (user)

**AI agent used:** Codex; frontend-design skill

**Branch / PR / Issue:** Existing feature/mvp-completion; direct assignment,
no GitHub Issue or PR created

**Date:** 2026-10-11

**Status:** Requirements ready for review; implementation pending

## Summary (human-readable)

Updated project requirements after the leader rejected the current UI. White
surfaces and pastel green/red/purple are required. Social follows Instagram Home,
Discover ShopeeFood, Planner MyFitnessPal, Together/Memories Locket + Strava.
Profile avatar and daily selected-plan nutrition are now target features, with
work items, user journeys, acceptance checks and ownership/contract dependencies.
Current application behavior has not changed.

## Changed files

- DESIGN_SYSTEM.md — screen hierarchy, white-first palette, token proposals and
  rendered visual acceptance requirements.
- PRODUCT_SCOPE.md — updated feature acceptance, avatar and daily nutrition.
- DECISIONS.md — direct authorization, superseded guidance and remaining decisions.
- docs/features/UI-REFRESH.md — detailed six-screen work breakdown, privacy,
  nutrition partial-data semantics, dependencies and future test plan.
- docs/APPROVALS.md — requested planning-document changes authorized by this turn.
- docs/features/LOCAL-MVP.md and MVP-COMPLETION.md — historical baseline notices.
- docs/UI_STATUS.md, RESUME.md and README.md — new requirements versus prior delivery.
- docs/API.md, SCHEMA.md and DATA.md — planned extension notes; current contracts
  and importer remain unchanged.
- docs/PR_UI_REQUIREMENTS.md — review description for this documentation slice.
- This handoff — actual scope, validation and follow-up.

## API / schema / shared-contract impact

Shared product/design requirements changed by explicit leader instruction.
No runtime API/DB change, migration, package, generated OpenAPI or image asset.
Future avatar metadata/media, nutrition/catalog imagery and private daily-plan
storage need owner/impact review. Current DB remains 0003. No existing records,
credentials, private photos or GPS data were accessed or modified for this task.

## Actual tests and results

- `git diff --check -- <12 edited tracked requirement/status documents>` — passed;
  Git printed line-ending conversion notices only. Cached pre-existing changes
  were not rewritten or staged.
- Read-only Python Markdown validation over all 15 task documents — passed:
  40 relative links resolve; UTF-8 reads, whitespace and conflict-marker checks
  pass. New untracked specification/review/handoff files are included.
- Python/Node tests, TS typecheck, lint and application build: not run; no code changed.
- Manual/rendered UI and physical device tests: not run; target UI not implemented.
- Existing MVP-COMPLETION/MVP-WEB evidence was read, not re-executed or relabeled.

## Known problems / incomplete criteria

- Current UI still uses prior layouts and a warm-white background; new reference
  layouts and avatar/daily nutrition have not been built.
- Avatar readers, nutrition serving/source process, daily plan retention/history
  and catalog imagery rights require review. Detailed options/recommendations are
  recorded in DECISIONS.md and UI-REFRESH.md; proposals are not implied approvals.
- Social audiences/interactions/moderation and Memories edit/delete remain OPEN.
- Earlier browser sandbox blocker and native GPS/device checks remain outstanding.

## Integration notes and next agent instructions

Read the new spec and source before assigning scoped implementation Issues.
Preserve the existing branch and all staged/unstaged work. Do not treat old test
counts as evidence for these new features. Follow existing media/auth/services
and plan migrations that preserve existing local data. Resolve OPEN policies
before their affected implementation, then run the specified meaningful tests
and render/review each screen with real API data.

No commit, push, merge, deployment or Issue Done action was performed.

## Security/privacy notes

Private Social and participant-only Memories stay binding. Avatar ownership and
reader checks remain server-side. Sanitize images and avoid public upload mounts
or token URLs. Nutrition needs provenance and honest unknown/partial labels;
planned meals must not imply consumption. No new precise-location exposure,
background tracking or cloud dependency is introduced by the references.
