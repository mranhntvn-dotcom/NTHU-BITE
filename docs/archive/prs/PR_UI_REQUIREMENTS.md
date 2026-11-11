# UI-REQUIREMENTS-2026-10-11 — Review description

The leader rejected the current UI and requested a white/pastel design with
screen-specific references, plus Profile avatar and daily Planner nutrition.
This change replaces generic design guidance with concrete target layouts and
adds feature work items, acceptance checks and contract-review dependencies.

**Assignment:** direct project-leader request; no GitHub Issue/PR created.

**Branch:** feature/mvp-completion (existing work preserved).

**Impact:** shared design and product requirements; documentation only.

- Social: Instagram Home photo feed; Discover: ShopeeFood food discovery;
  Planner: MyFitnessPal daily diary; Together/Memories: Locket + Strava.
- Profile: avatar preview/save/replace/remove with local sanitized media and
  owner mutation; reader policy requires approval.
- Planner: selected-day kcal and protein/carbohydrate/fat summaries, meal detail,
  planned/consumed distinction, source-backed values and partial-data handling.
- Align decisions/scope/design with current-contract notes and resume/UI status.
  Existing privacy and Together rules remain; earlier verification stays historical.

No application code, dependency, API implementation, migration or generated
OpenAPI changed. Exact avatar/nutrition/daily-plan contracts, source/retention
decisions and non-white token values require implementation review.

Validation: documentation whitespace and local-link checks are recorded in
[the handoff](../../handoffs/UI-REQUIREMENTS-2026-10-11.md). Application tests, build and
manual UI were not run because this task changes requirements only.
Review the target screen hierarchy and OPEN decisions before assigning implementation.
No commit, push, merge or deployment is part of this task.
