# NTHU BITE — Project Handbook

> **Discover. Eat. Connect. Remember.**  
> Team: 3 students · NTHU Introduction to Programming (I) · Target demo: **2026-12-27**  
> Proposal: **2026-10-31** · First pitch: **2026-11-24**

This documentation package is a **project planning and engineering baseline**, not an implemented codebase. It is designed for a three-person, AI-assisted team using **Codex CLI, Claude Code, and/or Antigravity**. All three members develop both frontend and Python backend within their feature ownership areas.

## Read first

| Reader | Read order |
|---|---|
| All members | `README.md` → `docs/PRODUCT_SCOPE.md` → `docs/TEAM_WORKFLOW.md` → `docs/DECISIONS.md` |
| Any AI coding agent | `AGENTS.md` → assigned GitHub Issue → `docs/ARCHITECTURE.md` → relevant feature/API/design specs → existing code/tests |
| PR reviewer | Issue → changed code → tests → `docs/handoffs/<ISSUE-ID>.md` → affected source-of-truth docs |

## Documentation index

- [`docs/DECISIONS.md`](docs/DECISIONS.md) — agreed decisions versus implementation recommendations versus unresolved product rules.
- [`docs/PRODUCT_SCOPE.md`](docs/PRODUCT_SCOPE.md) — MVP, feature acceptance criteria, stretch goals and boundaries.
- [`docs/TECH_STACK.md`](docs/TECH_STACK.md) — stack, development standards and zero-cost choices.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — modular monolith, modules, data ownership, API, auth, media.
- [`docs/TEAM_WORKFLOW.md`](docs/TEAM_WORKFLOW.md) — ownership, GitHub Issues/Projects, Git branching, PR approval, AI sessions and handoff.
- [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md) — visual/motion guidelines and freedom for feature owners.
- [`docs/QUALITY_SECURITY_DEMO.md`](docs/QUALITY_SECURITY_DEMO.md) — definition of done, CI, security and multi-device demo.
- [`docs/templates/ISSUE_TEMPLATE.md`](docs/templates/ISSUE_TEMPLATE.md) — issue definition template.
- [`docs/templates/HANDOFF_TEMPLATE.md`](docs/templates/HANDOFF_TEMPLATE.md) — required per-task handoff.
- [`docs/templates/PR_TEMPLATE.md`](docs/templates/PR_TEMPLATE.md) — required PR checklist.
- [`AGENTS.md`](AGENTS.md) — shared instructions for *all* coding agents.

## Guiding rules

1. **Build the core flow before extras.** A working integrated product beats a large collection of partial screens.
2. **One source of truth.** Approved decisions and current contracts beat old chat histories. Conflicts go to humans.
3. **Every member is full-stack.** Ownership is by *feature*, not by programming language.
4. **AI proposes and implements; humans decide and own quality.** Never merge unreviewed agent output.
5. **Zero-cost, local-first MVP; cloud-ready boundaries.** No paid hosting required for the final demo.

## What to do next (no code assumed)

1. Confirm member names against provisional feature assignments.
2. Create one private GitHub repository and GitHub Project. Apply protected `main` + PR reviews if supported by the team's repository settings.
3. Convert scoped slices into Issues with acceptance criteria, prerequisites and a single owner.
4. Resolve items flagged **OPEN** in `docs/DECISIONS.md` only when they block the relevant task.
5. Implement the smallest end-to-end path first: local sign-in → find food → create post → two-user Together check-in → shared memory.
