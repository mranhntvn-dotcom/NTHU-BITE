# Team Workflow — Human-Led, AI-Assisted

## People, not agents, own outcomes

Three members each own an end-to-end feature area **including TypeScript UI, Python API/business logic, schema coordination, tests, docs, and demo**. Owners can request help and pair-review across features; rebalance if Together/Auth turns out heavier. The leader owns prioritization and coordination, not every line of code.

| Member (provisional) | Full-stack ownership | Dependency hotspots |
|---|---|---|
| A | Discover + Planner | Food data contract, Social food tags |
| B | Local Auth + Profile + Social | Global user IDs, protected media, shared auth context |
| C | Together + Memories + Streak | Users, canteen references, GPS, privacy |

Assign actual names in GitHub and agree on backup reviewers. Everyone must understand and run the whole app, not only their module.

## GitHub Project workflow

`Backlog → Ready → In Progress → In Review → Done`.

Issue required fields: `ID`, owner, priority, dependencies, problem/user story, scope/out-of-scope, explicit acceptance criteria, changed API/schema expectations, test plan, and links to contracts/design. Use one member as the **single accountable owner** per Issue, though others may contribute.

**Issue sizing:** aim for a reviewable vertical slice rather than a whole feature. Split tasks when more than one API/schema boundary, too many screens, or multiple independent acceptance tests are involved.

## Git branching and Pull Requests

1. Update local `main` from origin and create `feature/FOOD-003-budget-filter` (example).
2. Give AI a bounded task prompt with Issue ID and allowed scope; review agent plan before large edits.
3. Commit meaningful, tested increments; never commit `.env`, DB files, uploads, credentials or private location data.
4. Add `docs/handoffs/FOOD-003.md` documenting the work. Update current contracts/specs **in the same PR** if changed.
5. Push the branch; open a PR linking Issue + handoff. Attach test results and screenshots/video when UI changes.
6. Another member reviews. Fix feedback and run integration checks. Only humans merge.
7. Pull updated `main` before starting next task. Set Issue `Done` only after merged and verified in shared app.

### Approval by impact

- **Low:** within owned feature, no shared contract changes → routine other-member PR review.
- **Medium:** additive/compatible API, shared component or schema affects others → affected owner reviews before merge; notify them early.
- **High:** breaking API, shared auth/data model, cross-feature refactor, navigation/config or security policy change → leader **and** affected owners approve before implementation; document rationale.

A routine PR review remains mandatory even for low-impact changes.

## AI work protocol — every coding session

**Before:** Read `AGENTS.md`, Issue, architecture, applicable feature spec, API contract and current code/tests; inspect repo state. Return a short plan, impacted files and assumptions. **Pause if a contract is missing or contradictory.**

**During:** Stay on the assigned branch and feature. Implement incrementally. Run relevant tests; keep evidence. Ask humans before widening scope or changing shared infrastructure. Do not invent tests, data or achievements.

**After:** Summarize results, changed files, migrations/contracts, tests actually run, outstanding issues, next step; create/update per-task handoff. Do not claim success on an unrun command. Do not autonomously approve or merge PRs.

If context expires or the team switches Codex ↔ Claude ↔ Antigravity, the new agent **reads files and Issue/handoff**; chat history is not the project source of truth.

## Weekly coordination (suggested)

- 15–25-minute weekly meeting: each member demonstrates a working slice, reports blockers, raises contract changes, commits to 1–3 next Issues.
- Record meeting minutes in GitHub (Issue/discussion or `/docs/meetings/`) to satisfy coursework's weekly documentation requirement.
- Leader checks that integrated `main` builds and tracks risk to 24 Nov/27 Dec checkpoints.
- Finish module-to-module contracts early; don't postpone merging all three features until December.

## Example Issue/branch/PR chain

`FOOD-003` Issue → `feature/FOOD-003-budget-filter` → implementation + tests → `docs/handoffs/FOOD-003.md` → PR `Closes #NN` → teammate review → CI green → merge → integration smoke test → Done.
