# NTHU BITE

Discover. Eat. Connect. Remember.

A campus food/social app for NTHU students, built by **three teammates, each owning a full-stack feature area with an AI assistant**. The repository contains an Expo/React Native/TypeScript client, FastAPI/Python server, SQLite storage, APIs, and tests. Existing code does not imply product acceptance.

| 2026 milestone | Expected outcome |
| --- | --- |
| **31 October - Proposal** | Proposal and a target of 50% Core MVP supported by verified acceptance criteria |
| **24 November - First pitch** | Integrated Core MVP with working multi-account journeys |
| **27 December - Final** | Stable product, selected differentiating features, device verification, and demonstration |

## Local development

The repository provides a unified [Makefile](Makefile) and [WORKFLOW.md](WORKFLOW.md):

```bash
make dev     # Start FastAPI backend (8000) & Expo web client (8081)
make test    # Run full verification (Python/API and script tests, Ruff, Node tests, types and lint)
make lint    # Lint backend & client
make clean   # Clean temporary build and cache artifacts
```

## Start working

**This checkout is active feature work, not an accepted release. Confirm the published integration branch with the team before cloning or merging.**
Follow [WORKFLOW.md](WORKFLOW.md) and [GETTING_STARTED.md](docs/GETTING_STARTED.md) to understand roles, install dependencies, run locally, and create a task branch. For a teammate starting Social in Antigravity, use [the Social quickstart](docs/ANTIGRAVITY_SOCIAL_QUICKSTART.md).

**Project language: English for all maintained documentation and app interface text.** User-generated content and verified source names retain their original meaning; see [DECISIONS.md](DECISIONS.md).

1. Read [product scope](PRODUCT_SCOPE.md), [team workflow](WORKFLOW.md), and [file ownership](docs/FEATURE_OWNERSHIP.md).
2. Follow setup instructions or run `make dev`.
3. Receive an Issue with an owner, acceptance criteria, and allowed paths. Branch from the agreed baseline and use [the AI task template](templates/AI_TASK_TEMPLATE.md).
4. Implement -> run `make test` -> write a handoff -> open a PR -> obtain another teammate's review.

## Current layout

```text
apps/client/app/                 Expo routes and tabs
apps/client/src/                 API client, auth, components, and client logic
backend/app/core/                Shared infrastructure
backend/app/modules/food/        A: Discover + Planner
backend/app/modules/auth/        B: Accounts + Profile
backend/app/modules/social/      B: Social + Friend/Follow
backend/app/modules/together/    C: Together + Memories + Streak
backend/migrations/              One shared migration history; coordinate edits
backend/tests/                   Unit/API/migration tests
scripts/                        Local tools and scope checks
docs/features/                  Feature/task specifications
docs/handoffs/                  One handoff per task
templates/                     Issue, AI task, PR, and handoff templates
```

Tabs currently have separate files; API client/types and some components remain centralized. [The feature extraction plan](docs/FEATURE_OWNERSHIP.md#proposed-target-code-layout) identifies work not yet performed. Do not assume target directories already exist.

## Sources of truth

[APP_DESCRIPTION.md](docs/APP_DESCRIPTION.md) introduces the product, users, journeys, business rules, permissions, data/API, architecture, limitations, and future directions.

| Topic | Primary source |
| --- | --- |
| Approved and OPEN decisions | [DECISIONS.md](DECISIONS.md) |
| Product scope and criteria | [PRODUCT_SCOPE.md](PRODUCT_SCOPE.md) |
| Roadmap and measuring the 50% target | [ROADMAP](docs/ROADMAP.md) |
| Owners, shared files, dependencies | [FEATURE_OWNERSHIP](docs/FEATURE_OWNERSHIP.md) |
| Git, AI, review, integration | [TEAM_WORKFLOW](TEAM_WORKFLOW.md) |
| Architecture | [ARCHITECTURE](ARCHITECTURE.md) |
| Technology, design, quality | [TECH_STACK](TECH_STACK.md), [DESIGN_SYSTEM](DESIGN_SYSTEM.md), [QUALITY_SECURITY_DEMO](QUALITY_SECURITY_DEMO.md) |
| API and database | [API](docs/API.md), [SCHEMA](docs/SCHEMA.md), [OpenAPI](docs/openapi.json) |
| Mandatory agent rules | [AGENTS](AGENTS.md) |
| Cleanup audit | [REPOSITORY_CLEANUP](docs/REPOSITORY_CLEANUP.md) |
| Implementation and historical records | [Documentation index](docs/README.md) |

The MVP runs locally/on a LAN. Each developer has separate environment files, database, and media. Do not commit credentials, SQLite files, private images, dependencies, or caches. No paid services are required.

Older reports/checkpoints are evidence from their recorded date, not current release status. Check branch/commit, code, tests, and PR review before claiming completion.
