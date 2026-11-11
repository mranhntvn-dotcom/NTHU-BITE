# Team workflow - three people, three AI assistants

Each teammate owns an area from UI -> API -> Python business logic -> tests -> demo. A/B/C are proposed roles; the leader assigns real names and reviewers in GitHub before assigning Issues. The leader is one of A/B/C, not a fourth member. All maintained documentation and app interface text use English.

## Assignments

| Role | Features | Default reviewer |
| --- | --- | --- |
| A - Food | Discover, Planner, catalog, algorithms, nutrition/scheduling | B |
| B - Accounts/Social | Auth, Profile/avatar, Social, Friend/Follow/Block | C |
| C - Together | Invitations/check-in, Memories, Streak/recovery, GPS | A |

Directly affected owners also review, regardless of this rotation. B owns substantial shared foundations: keep tasks small, reserve time for auth/relationship support, and rebalance workload weekly. Tab count and lines of code do not measure contribution.

[FEATURE_OWNERSHIP.md](docs/FEATURE_OWNERSHIP.md) maps existing owner files and shared hotspots. Reading the whole repository is allowed; editing is limited to the task and owner scope.

## Setting up each teammate's machine

**Temporary shared-baseline workflow:** `main` still contains the initial snapshot. Follow [GETTING_STARTED.md](docs/GETTING_STARTED.md) to clone `team/development-baseline` and use scope base `origin/team/development-baseline` until the team reviews/merges it. The `main` examples below describe the standard workflow after that integration.

Each teammate **clones the whole repository** onto their own machine and runs both client and backend. Use the URL supplied by the leader. Do not download separate tabs or share `.venv`, `node_modules`, `.env`, databases, or media. Download ZIP is suitable for reading; development and PRs require Git clone. These commands assume a fresh clone and clean working tree:

```powershell
git clone <REPOSITORY_URL> NTHU-BITE
Set-Location NTHU-BITE
git switch main
git pull --ff-only origin main
python --version
node --version
```

Install versions from `.python-version` / `.nvmrc` and check `apps/client/package.json` engines. Do not edit the lockfile to accommodate an incompatible local Node/Python version. The following assumes `python` resolves to the required version; Windows can use the matching `py` launcher version.

```powershell
python -m venv backend/.venv
& ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location apps/client
npm.cmd ci
Set-Location ../..
Copy-Item backend/.env.example backend/.env
Copy-Item apps/client/.env.example apps/client/.env
```

Only copy an example when the local environment file does not exist; configure URLs for your machine. Read [RUNNING.md](docs/RUNNING.md), then run:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1 -CheckOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1
```

The launcher may migrate the database **on the current machine**. Never point it at another teammate's database. Import DEMO data explicitly through RUNNING.md when needed; do not exchange real databases. On a phone, use the backend machine's LAN IP as API URL, not localhost. Check host/CORS/device permissions; the launcher defaults to loopback.

If a checkout has mixed uncommitted work, do not blindly switch/pull/reset/stash. Owners first inventory, separate, and commit their work without overwriting anyone else's changes. The team reviews and tests the selected baseline before branching. The repository is not automatically merged into a baseline.

## One Issue -> one branch -> one PR

GitHub Project: Backlog -> Ready -> In Progress -> In Review -> Done. Avoid three semester-long feature branches. Each task should take roughly 1-3 days with a verifiable outcome, such as FOOD-014-sort-price rather than "build the entire Planner."

Use [the Issue template](templates/ISSUE_TEMPLATE.md): owner, acceptance criteria, allowed/shared paths, dependencies, API/schema impact, tests, reviewer. Prefix tasks FOOD-*, AUTH-*/SOCIAL-*, TOGETHER-*, or SHARED-*.

With a clean working tree:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
git switch -c feature/FOOD-014-sort-price
```

1. Give the AI the Issue and [AI_TASK_TEMPLATE.md](templates/AI_TASK_TEMPLATE.md).
2. The AI reads rules/code and states a plan; the owner checks scope before substantial edits.
3. Implement in allowed files, test, and make meaningful incremental commits.
4. Before a PR, fetch remote changes and integrate `origin/main` when needed. Prefer merge for published/shared branches; do not independently rebase and force push.
5. Review each file's diff. Stage only task paths, not `git add .` in a mixed workspace.
6. Create `docs/handoffs/<TASK-ID>.md`. Open a PR with actual test results, UI screenshots/video, and unmet criteria.
7. Another teammate reviews. After approval and passing checks, a **human** merges, runs the shared smoke flow on `main`, and then moves the Issue to Done.

AI may prepare a PR; push/open PR only with the owner's explicit authorization. AI must not merge, approve, force push, reset/clean, or resolve entire conflicting files with "accept ours/theirs." Affected owners decide contract conflicts.

## Scope checks before a PR

From the repository root, using the installed Python, for example A:

```powershell
python scripts/check_scope.py --owner food --base origin/main
```

B uses `social`; C uses `together`. The command includes branch commits, staged/unstaged changes, and nonignored untracked files. Renames check both old and new paths. It does not modify Git or files. Unclassified files are shared.

Declare approved shared files by exact path:

```powershell
python scripts/check_scope.py --owner food --base origin/main --approved-shared docs/API.md
```

Repeat `--approved-shared` for each file and link the approval in the PR. This argument **does not prove approval**; reviewers check it. It cannot exempt another owner's files. Do not use `--base HEAD` to hide committed changes. A mixed-task workspace may correctly fail the gate; do not alter policy or delete another person's files to make it pass.

## Shared code and contracts

| Impact | Example | Required handling |
| --- | --- | --- |
| Low | Feature-local UI/logic with unchanged contracts | Owner implements; another person reviews the PR |
| Medium | Compatible new API, shared component, additive schema | Write the contract first, notify affected owners; they review before merge |
| High | Breaking API, auth/privacy, navigation/config, cross-feature refactor | Leader **and** affected owners approve the plan before implementation |

If an OPEN decision blocks work, ask in the Issue and continue only independent work. "Polish/optimize my feature" does not authorize changes to auth, schema, or shared components. New APIs update backend schemas, client types, API docs, OpenAPI, and regression tests in the same PR. Backend owns validation/authorization.

Migrations share one Alembic history. Owners propose their tables; the integrator coordinates revision/down_revision against the latest `main`. Never edit applied/merged migrations. Test empty databases and upgrades on synthetic copies. Do not migrate another teammate's demo database. Make small hunks in shared API/types files; avoid whole-file formatting and edits for other owners without a coordinated task.

## Testing and integration

Within a feature, run relevant tests, TS typecheck/lint for TypeScript changes, and manual UI checks for screen changes. PRs distinguish Passed/Failed/Not run. Old handoff counts are not new evidence.

Before merging a baseline/demo, run all backend tests + Ruff, client tests + typecheck/lint + web export, and migration checks for schema changes. Use RUNNING.md. Integration smoke: two accounts sign in -> Discover -> Planner -> Social -> friendship -> mutual Together confirmation -> Memories -> Streak. Verify a third account cannot read private content.

GitHub PR CI and branch protection are proposed when the leader has access; the teamwork setup task did not configure them. The scope gate is not yet automated in CI. Reviewers require logs and inspect diffs. Add CODEOWNERS after actual GitHub usernames are assigned; it complements review and does not restrict local edits.

## Coordination rhythm

- Daily: update the Issue with results, blockers, and planned shared-file edits.
- At least twice weekly: integrate small approved PRs; do not postpone all integration to the end.
- Weekly: a 20-30 minute live demo, backlog review, workload balancing, contracts, meeting note. Limit each person to one major active feature task.
- Before pitches/final: explicitly assign a weekly integrator, independent of AI choice. All three run the same human-selected commit/tag.

AI does not independently message the team. Owners communicate through Issues/PRs and include decision links in later prompts. Individual AI chat histories are not policy sources.

See [ROADMAP.md](docs/ROADMAP.md) for deadlines and proposed 50% measurement. Progress means integrated, tested, explainable journeys, not a count of screens.
