# TEAMWORK-SETUP — Repository hygiene and three-person AI workflow

**Owner:** Project leader / shared coordination; A/B/C names pending.
**AI:** Codex.
**Assignment:** Direct user request, no GitHub Issue supplied.
**Branch:** Existing feature/food-discovery-sorting; mixed dirty work preserved.
**Date:** 2026-10-14.
**Status:** Ready for review for hygiene/docs/tooling; runtime extraction proposed separately.

## Outcome

The old entry documents described an unimplemented project and stale schema 0004.
README/docs index now point to actual source/contracts, ownership, onboarding,
team workflow and milestone gates. Three AI users have exact current file boundaries,
nested agent rules, a bounded-task template and a local scope gate.

Deadlines: 31 October Proposal/target 50% Core MVP, 24 November MVP first pitch,
27 December final. The user's correction supersedes the briefly stated November
final. Weighting/feature-freeze/extensions are proposals, not current completion
claims, new product approvals or course grading rules.

## Changed paths

- README.md, docs/README.md: canonical navigation/onboarding and source-vs-history distinction.
- TEAM_WORKFLOW.md: clone/setup, three feature owners, branches, scope checks,
  approval/review, integration, migration ordering and AI boundaries.
- AGENTS.md, ARCHITECTURE.md: correct root paths/current layout and teamwork links.
- DECISIONS.md, PRODUCT_SCOPE.md, docs/APPROVALS.md: additive record of direct
  assignment and deadlines; preserve prior unrelated dirty changes in these files.
- docs/FEATURE_OWNERSHIP.md, docs/ROADMAP.md, docs/REPOSITORY_CLEANUP.md:
  audit, ownership/dependencies, staged extraction plan and milestone evidence gates.
- docs/ownership.json, scripts/check_scope.py, scripts/test_check_scope.py:
  first-match rules, default-shared scope gate and behavioral Git/policy tests.
- apps/client/AGENTS.md; backend/app/core/AGENTS.md;
  backend/app/modules/{auth,food,social,together}/AGENTS.md: scoped guidance.
- templates/{ISSUE_TEMPLATE,PR_TEMPLATE,HANDOFF_TEMPLATE,AI_TASK_TEMPLATE}.md:
  allowed/shared paths, approvals, base/reviewer, handoff and AI task boundary.
- handoffs/README.md: canonical pointer to docs/handoffs/; no historical paths moved.
- docs/PR_TEAMWORK_SETUP.md and this handoff: review materials.
- .cache/: **3,769 staged index deletions** via git rm -r --cached -- .cache.
  All local cache files retained; .gitignore already excludes cache.

## Contracts, data and impact

No app runtime file, API, DB model/migration, public export, navigation, dependency
or private data changed by this task. Auth/Food runtime modifications seen in the
working tree predate this assignment and must not be included accidentally.
Ownership/documentation/tooling changes follow the direct cleanup/teamwork request.
Runtime extraction is High impact under the existing workflow: leader and affected
owners review the concrete sequence before implementation. Product OPEN remains OPEN.

git rm initially failed because the sandbox could not write .git/index.lock;
the same index-only command succeeded through the escalation mechanism. No file
deletion on disk or history rewriting. Only cache removals are staged by this task;
new docs/tooling remain unstaged/untracked until the human selects paths to commit.
Cache remains in old commits, so full historical clone size is not immediately fixed.

## Actual verification

- backend/.venv/Scripts/python.exe -B -m unittest discover -s scripts -p test_check_scope.py -v:
  **10 passed**. Real temporary Git repos cover branch commits, index/worktree,
  net-reverted staged edits, untracked/ignored, deletion, rename paths with spaces,
  missing base and no side effects. Policy checks cover shared/foreign paths and approvals.
- backend/.venv/Scripts/python.exe -B -m unittest discover -s scripts -p test_*.py -v:
  **31 discovered, 30 passed, 1 skipped**. Skip: missing-dependency launcher path
  because dependencies are installed. Printed failed-check fixture messages are
  expected checkpoint tests; the unittest suite itself passed.
- Ruff on scripts/check_scope.py and scripts/test_check_scope.py: **passed**.
- Local Markdown target existence check in 13 entry/planning docs: **81 links passed**.
  This checks path existence, not every historic link or Markdown anchor.
- Scoped git diff --check for modified task docs/templates and cached diff: **passed**
  after removing newly introduced trailing spaces. Full-workspace check also found
  an existing blank line at EOF in apps/client/tests/api.test.mjs; not changed here.
- git ls-files -- .cache: **0 remaining tracked entries**; .cache/npm still exists.
- check_scope.py --owner food --base main: **exit 1 expected**, detecting mixed
  shared/other-owner changes, including staged cache removal. Local main was used
  for this audit probe; it is not a claim that this mixed branch passes a Food gate.

Not run: full backend pytest/API/startup, client tests/typecheck/lint/export,
browser/native device flows, real DB migration, fresh clone/network install,
remote CI or GitHub settings. Those are not validated by docs/tooling tests.

## Review and next steps

1. Review only TEAMWORK-SETUP paths/hunks and staged cache deletion, preserving
   existing app/business changes. Do not git add all or claim a clean worktree.
2. Assign real names and GitHub accounts; create Issues and configure actual
   branch protection/CI/CODEOWNERS in a separately reviewed setup task.
3. Select an integrated baseline through owner review/full regression. Reconcile
   stale daily-plan statements in API/SCHEMA docs with actual 0006 DDL and approvals;
   do not treat this audit as approval of nutrition/retention policies.
4. Review the API-facade/screen-extraction sequence in FEATURE_OWNERSHIP.md, then
   implement one small PR at a time on isolated feature branches.
5. Each developer clones the same reviewed baseline with their own env/DB/media.

No commit, push, PR publication, merge, deployment or Issue-Done action performed.
