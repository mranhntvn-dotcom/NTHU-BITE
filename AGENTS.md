# Shared Rules for AI Coding Agents — NTHU BITE

Applies to **Codex CLI, Claude Code, Antigravity, and any future agent**. This is the shared rulebook, not an instruction to invent an implementation without a human-assigned Issue.

## Mission and boundaries

Build NTHU BITE as an NTHU campus food/social app, with **Expo + React Native + TypeScript** client and **Python FastAPI modular monolith** server. MVP is **local-first** with SQLite and secure local photo storage. Milestones: **2026-10-31 Proposal / target 50% Core MVP**, **2026-11-24 MVP first pitch**, **2026-12-27 final demonstration**. See `docs/ROADMAP.md` for proposed measurable gates; do not claim a current completion percentage without evidence. Maintain **>=50% Python** in line with the *actual* I2P grading definition (verify with TA). See `DECISIONS.md` for binding versus recommended choices.

## Read efficiently

Start with [docs/AGENT_CONTEXT.md](docs/AGENT_CONTEXT.md): code map, what to read per task type, and large generated/historical files to skip. Find prior work through [docs/handoffs/INDEX.md](docs/handoffs/INDEX.md). The checklist below still applies; for long shared files, read the sections relevant to the task.

## Required startup checklist

1. Read this file and the assigned GitHub Issue or explicit direct task assignment. Do not invent an Issue number.
2. Read `DECISIONS.md`, relevant parts of `ARCHITECTURE.md`, `TEAM_WORKFLOW.md`, `docs/FEATURE_OWNERSHIP.md`, nested AGENTS.md instructions, relevant feature/design/API specifications, and linked prior handoff.
3. Examine repository status and existing implementation; **do not assume the codebase matches examples in docs**.
4. State task goals, planned files, dependencies, security implications, test plan and uncertainties. Ask a person before proceeding if a binding rule is unclear.

## Coding rules

- Use **English for all maintained project documentation and app interface text**, including labels, accessibility text, errors, onboarding, and server-generated user messages. This is the leader's explicit 2026-10-15 requirement for the multilingual team. Preserve user-generated content, identifiers, source URLs, and verified proper names; do not translate private user data or alter contracts as a language cleanup.
- Respect **Feature Ownership**. Stay inside the named task; avoid unrequested refactors and unrelated formatting.
- Never change shared APIs, schemas, authentication, navigation, design tokens or build configuration without classification/approval under Impact-Based Approval.
- Favor code reuse: existing services, typed API client, shared tokens/components before building duplicates.
- Keep algorithms and authorization server-side; do not trust client-provided user IDs, prices, timestamps or GPS as definitive proof.
- Implement input validation, access checks, meaningful error cases and tests. Do not conceal failing tests.
- No paid services, no implicit cloud dependency in the local MVP. Never leak private images, precise locations, secrets or credentials.
- Avoid large dependency additions without rationale and human approval.
- If specs are OPEN, present options and ask owner; **do not silently decide**.
- Read any feature to understand dependencies, but edit only the task's allowed paths and owner scope. `docs/ownership.json` is the machine-readable file map; unclassified paths are shared. Run `scripts/check_scope.py --owner <food|social|together> --base origin/main` before handoff when that reference is available. Otherwise use an explicitly reviewed alternative base.
- Shared-file command-line exemptions are bookkeeping, not approval. Never change ownership policy, use a misleading diff base, or reclassify a file to hide out-of-scope edits.
- Each developer uses a separate clone/database/env. Never overwrite another developer's local work or share credentials/DB/media as source. Do not switch/pull/stash a dirty mixed-task workspace without resolving ownership first.
- Prefer small feature PRs. Moving routes, shared API/types, feature directories, migrations or public exports is not incidental cleanup; cross-feature refactors require impact approval under TEAM_WORKFLOW.md.

## Required completion checklist

- Run and report relevant checks (Python unit/API tests, TS typecheck/lint, manual UI if human needed); say explicitly what was **not** run.
- Update API/schema/design specs when changed, with approval as needed.
- Create `docs/handoffs/<TASK-ID>.md` from template (or update it if already exists).
- Summarize implementation, touched files, API/DB changes, actual tests, risks and human follow-up.
- Prepare PR description; do not merge to `main`, force push, bypass review, or mark Issue Done yourself.

## Agent task prompt skeleton

> Implement GitHub Issue `<TASK-ID>` on a new feature branch. Read AGENTS.md, decisions, architecture, relevant feature/API/design specifications, tests and existing code. Before editing, summarize plan and affected files. Respect owner scope. If shared contracts must change, stop and request impact approval. Implement and test the smallest complete slice. Add a per-task handoff describing actual results, unmet acceptance criteria, migrations and integration risks. Do not merge or claim tests passed unless you ran them.

## Conflicts

Current explicitly approved decisions take priority over examples and stale discussion. A conflict between an Issue, documentation and actual implementation must be surfaced to a human; never resolve by guessing silently.
