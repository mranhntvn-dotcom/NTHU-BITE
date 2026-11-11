# Share the development snapshot and three-person onboarding

Main still contains the initial repository, while the working implementation and
team workflow are on a development branch. This snapshot shares the current
Food/Auth/planner implementation, schema 0006 and TEAMWORK-SETUP materials on
team/development-baseline so teammates can clone one consistent source version.
It includes existing work for human review, not only the earlier docs task.

GETTING_STARTED documents exact clone/setup, independent task branches, isolated
local env/DB/account data and the temporary review base. A fresh-start failure was
fixed by extending the catalog importer's existing schema allowlist to 0006;
the added migration/import test verifies successful import, duplicate rejection
and preserved rows. No new API, migration or auth policy is introduced by that fix.

Validation: backend 141 passed; client 42 passed; script suite 30 passed/1 skipped;
Ruff, TS typecheck/lint, normal web export and real HTTP startup smoke passed.
One Starlette deprecation warning remains. Browser/native/LAN and fresh-machine
installation were not run. Product OPEN decisions and device acceptance remain.

Cache files are removed from the source snapshot but retained locally/in Git
history. No private env, database, media or generated build should be committed.
No main merge, force push, release, settings or collaborator changes are included.

See [handoff](../../handoffs/TEAM-PUBLISH-001.md), [onboarding](../../GETTING_STARTED.md) and
[ownership/refactor proposal](../../FEATURE_OWNERSHIP.md). Prepared PR description only;
GitHub publication of this document is not PR approval or merge.
