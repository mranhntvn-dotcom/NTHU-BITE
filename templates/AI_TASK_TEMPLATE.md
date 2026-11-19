# Bounded AI task — <TASK-ID>

Owner: <A/food | B/social | C/together>.
Issue/direct assignment: <link or exact instruction>.
Branch: <feature/TASK-ID-description>; base commit: <SHA>.
Reviewer: <person>; integration owner: <person>.

Read AGENTS.md, nested rules, DECISIONS.md, ARCHITECTURE.md, TEAM_WORKFLOW.md,
docs/FEATURE_OWNERSHIP.md, applicable specs/contracts and previous handoff.
Inspect git status and actual code. Report unrelated existing changes without
overwriting, staging or undoing them.

Write maintained documentation and app interface text in English, including
accessibility labels and server-generated user messages. Preserve user content
and verified proper names; follow the language decision in DECISIONS.md.

## Outcome and acceptance

- User-visible result: ...
- Acceptance criteria including errors/authorization: ...
- Out of scope: ...

## Editing boundary

- Allowed files/directories within my feature: ...
- Shared files requested: ... / none.
- Approval links and exact shared changes approved: ... / none.
- Other owners' files: read-only; request an explicitly coordinated task if needed.
- API/schema/design dependencies and unresolved decisions: ...

Before editing, summarize intended files, impact, dependencies, security and tests.
Do the smallest complete slice. If a dependency is missing, explain the required
contract and continue only independent work. Do not duplicate auth, fork shared
components, change token policy, add dependencies or restructure another feature.

## Delivery

- Required checks: <specific commands/manual path>.
- Scope check: python scripts/check_scope.py --owner <owner> --base <reviewed-base>.
- Handoff: docs/handoffs/<TASK-ID>.md using the template, with actual evidence.
- Prepare PR description and list unmet criteria/risks.
- No auto merge, force push, reset/clean, real DB migration or deployment.
- Push/open PR authorization: <explicitly granted scope or not granted>.

Report only commands actually run. Do not mark the Issue Done yourself. The human
owner reviews the diff and another human reviews the PR.
