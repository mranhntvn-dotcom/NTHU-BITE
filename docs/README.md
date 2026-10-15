# Documentation index

## Joining the project

[APP_DESCRIPTION.md](APP_DESCRIPTION.md) describes the product in English: overview, features, journeys, permissions, architecture, API/data, verification, limitations, teamwork, and roadmap. It distinguishes existing implementation, requirements, OPEN decisions, and future ideas; primary contracts remain authoritative.

For a first clone, use [GETTING_STARTED.md](GETTING_STARTED.md) and the `team/development-baseline` branch until it is reviewed/merged into `main`. For a Social teammate using Antigravity, start with [ANTIGRAVITY_SOCIAL_QUICKSTART.md](ANTIGRAVITY_SOCIAL_QUICKSTART.md).

1. [Root README](../README.md): overview, layout, deadlines.
2. [TEAM_WORKFLOW](../TEAM_WORKFLOW.md): setup, branches, AI, review.
3. [FEATURE_OWNERSHIP](FEATURE_OWNERSHIP.md): file owners, shared hotspots, target layout, scope checks.
4. [ROADMAP](ROADMAP.md): 31 October, 24 November, 27 December, and progress measurement.
5. [DECISIONS](../DECISIONS.md), [PRODUCT_SCOPE](../PRODUCT_SCOPE.md), [ARCHITECTURE](../ARCHITECTURE.md), [AGENTS](../AGENTS.md): rules and contracts.

All maintained documentation and app interface text use English under the leader's 15 October 2026 instruction.

## Running and developing

- [RUNNING](RUNNING.md): local commands; old PID/database observations are historical.
- [DEPENDENCIES](DEPENDENCIES.md): environment and dependency troubleshooting.
- [API](API.md), [SCHEMA](SCHEMA.md), [OpenAPI](openapi.json): compare with the branch/commit under review; report discrepancies rather than silently changing contracts.
- [DATA](DATA.md), [catalog template](data/food-catalog.template.json), [DEMO catalog](data/demo-catalog.json): data and provenance.
- [DESIGN_SYSTEM](../DESIGN_SYSTEM.md), [QUALITY_SECURITY_DEMO](../QUALITY_SECURITY_DEMO.md), [MANUAL_TESTS](MANUAL_TESTS.md), [VERIFICATION](VERIFICATION.md): design and checks.
- [REPOSITORY_CLEANUP](REPOSITORY_CLEANUP.md): findings, completed cleanup, proposals.
- Templates: [Issue](../templates/ISSUE_TEMPLATE.md), [AI task](../templates/AI_TASK_TEMPLATE.md), [PR](../templates/PR_TEMPLATE.md), [handoff](../templates/HANDOFF_TEMPLATE.md).

## Specifications and history

- `features/`: feature/change specifications; newer DECISIONS entries and explicit approvals override older examples.
- `handoffs/`: one file per task, preserving test evidence and limitations at handoff time.
- `checkpoints.json`, `checkpoints/`, [PROGRESS](PROGRESS.md), [RESUME](RESUME.md): script-used checkpoint/recovery records, not an automatically maintained team progress dashboard. Do not edit generated records to imply completion.
- `PR_*.md`: prepared review descriptions; their presence does not mean a PR was opened or merged.
- [PROJECT_STATUS_2026-10-11](PROJECT_STATUS_2026-10-11.md), [PROJECT_PROGRESS_2026-10-15](PROJECT_PROGRESS_2026-10-15.md), [UI_STATUS](UI_STATUS.md): dated snapshots, potentially older than current code.
- [PRODUCT_STRATEGY](PRODUCT_STRATEGY.md): analysis/proposals, not approval to implement every feature or launch publicly.

Current source requires schema 0007, including Social/Together V2 and in-app notifications, on top of daily-plan/nutrition implementation. Source alone does not establish that any saved database was upgraded or OPEN product decisions were resolved. Use current decisions, diffs, tests, and evidence for the specific branch/commit.
