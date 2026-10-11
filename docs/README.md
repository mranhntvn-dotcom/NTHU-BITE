# Implementation and recovery index

Read [PROGRESS.md](PROGRESS.md) first when resuming.

Latest implementation: [UI-REFRESH handoff](handoffs/UI-REFRESH.md) and
[implementation contract](features/UI-REFRESH-IMPLEMENTATION.md). White/pastel
apple-design frontend and own avatar are delivered; daily nutrition/plans and
product choices remain pending. Current API/DB revision is 0004.

Requirements update: [UI-REFRESH.md](features/UI-REFRESH.md) (2026-10-11),
with root [design requirements](../DESIGN_SYSTEM.md),
[product scope](../PRODUCT_SCOPE.md) and [decisions](../DECISIONS.md).
Historical MVP checkpoints do not establish completion of the full refresh.

- [RESUME.md](RESUME.md): restore context from disk after interruption.
- [RUNNING.md](RUNNING.md): exact Windows install/start/test commands.
- [DEPENDENCIES.md](DEPENDENCIES.md): network permission diagnosis; no repeated install retries.
- [API.md](API.md) and [SCHEMA.md](SCHEMA.md): current written contracts and migration.
- [DATA.md](DATA.md): provenance rules and insert-only supplied-data import.
- [APPROVALS.md](APPROVALS.md): direct task authorization and pending decisions.
- [UI_STATUS.md](UI_STATUS.md) and [MANUAL_TESTS.md](MANUAL_TESTS.md): honest UI limitations.
- [PR_DESCRIPTION.md](PR_DESCRIPTION.md): prepared review description, not a published PR.
- [PR_UI_REFRESH.md](PR_UI_REFRESH.md): latest visual/own-avatar review description,
  with the remaining daily nutrition and product choices called out.
- [checkpoints.json](checkpoints.json): checkpoint definitions/state; journals in checkpoints/.
- [handoffs](handoffs): per-checkpoint summaries and actual command results.

Original planning documents remain at the repository root: AGENTS.md,
ARCHITECTURE.md, DECISIONS.md, TECH_STACK.md, PRODUCT_SCOPE.md, DESIGN_SYSTEM.md,
TEAM_WORKFLOW.md, QUALITY_SECURITY_DEMO.md and README.md. Original docs/ links
inside them were already stale when this task began; do not silently rewrite them.

Latest Instagram revision: [specification](features/UI-INSTAGRAM.md), [handoff](handoffs/UI-INSTAGRAM.md), [prepared PR description](PR_UI_INSTAGRAM.md).
