# TEAMWORK-SETUP — Make ownership, onboarding and milestones explicit

The repository tracked thousands of dependency cache files and its entry docs
still described an unimplemented app. Three developers editing central API/types
and shared UI lacked an exact file map for their AI tasks. This change removes
3,769 cache files from the index while retaining local copies, refreshes entry
docs and adds current file ownership, scoped agent rules and a read-only scope gate.

The workflow covers separate clones/env/databases, short task branches, approval
of shared changes, peer review and frequent integration. The roadmap targets 50%
Core MVP at 31 October, MVP at 24 November and final at 27 December 2026; its
weighting is proposed, with no claim about present completion.

Validation: 30 script tests passed/1 skipped, including 10 new scope tests; Ruff
passed; 81 local document link targets exist; task-scoped diff whitespace checks
passed. Cache is no longer tracked in the index and remains on disk. Full runtime,
device, fresh-clone and remote CI checks were not run. Full-workspace diff-check
also reports a pre-existing EOF blank line in the client API tests.

No app/API/schema/dependency changes. Source extraction is a concrete follow-up
plan requiring impact review; CI/branch protection/CODEOWNERS are not configured
by this PR preparation. Existing product OPEN decisions remain unresolved.

Review caution: current workspace contains unrelated uncommitted Food/Auth/API
work. Select only TEAMWORK-SETUP paths/hunks and the intentional staged cache
removal. Cache still exists in historical commits; no history rewrite is included.
See [handoff](../../handoffs/TEAMWORK-SETUP.md), [cleanup audit](../../REPOSITORY_CLEANUP.md),
[ownership/refactor plan](../../FEATURE_OWNERSHIP.md) and [roadmap](../../ROADMAP.md).

Prepared description only; no PR has been published or merged by this task.
