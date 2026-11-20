# Clone the project and develop with the team

Repository: https://github.com/mranhntvn-dotcom/NTHU-BITE

## Choose the correct branch

The shared development snapshot is **`team/development-baseline`**, recorded as published on 15 October 2026 before later feature work. Confirm the current integration branch with the leader; this historical baseline is not necessarily the latest Club code. It is a review/development baseline, not a fully accepted release, and has not been merged into `main`. Until the team reviews and merges it, start from this shared branch. Do not combine files copied from unrelated branches.

For Antigravity and Social, follow [the Social quickstart](ANTIGRAVITY_SOCIAL_QUICKSTART.md). All maintained documentation and app interface text use English.

If the repository is private, the leader invites teammates through Settings -> Collaborators -> Add people. Each teammate accepts with their own GitHub account. Never exchange passwords/tokens or embed credentials in clone URLs. See [GitHub's collaborator instructions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

## Clone on a new machine

Install Git, Python from `.python-version` (currently 3.13.15), and Node from `.nvmrc` (currently 24.20.0). Open PowerShell in the parent directory where you want to save the project:

```powershell
git clone --branch team/development-baseline https://github.com/mranhntvn-dotcom/NTHU-BITE.git
Set-Location NTHU-BITE
git log -1 --oneline
git switch -c feature/FOOD-001-short-description
```

The task name above is illustrative; replace it with your actual assignment. Use FOOD-* for A, AUTH-*/SOCIAL-* for B, and TOGETHER-* for C. Do not have all three teammates push into the shared baseline.

A full clone includes older tracked caches in Git history and may be large. Adding `--depth 1` downloads the latest snapshot faster, but limits history and usually tracks only the selected branch. Coordinate fetching additional history before review/merge; a missing merge base is not a passing check.

## Install dependencies and configure your environment

Run from the repository root with `python` pointing to Python 3.13:

```powershell
python -m venv backend/.venv
& ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location apps/client
npm.cmd ci
Set-Location ../..
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1 -CheckOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1
```

The launcher creates missing local environment files from examples, migrates the local database to schema 0014, configures sourced campus venues, prepares a local test account, and runs the backend/client. Open http://localhost:8081. Local test credentials are stored in `.local/test-account-username.json`; alternatively register your own account. Never commit/copy that file, `.env`, databases, uploads, or private media. A clone contains no real accounts/data from the leader's machine.

If Discover is empty, you may explicitly import synthetic catalog data once after migration, using another terminal at the repository root:

```powershell
Set-Location backend
& ./.venv/Scripts/python.exe -m app.modules.food.import_catalog ../docs/data/demo-catalog.json
Set-Location ..
```

The importer rejects occupied IDs instead of overwriting them. Do not delete the database to bypass a collision. This catalog is DEMO data, not verified NTHU menus. A fresh database may lack nutrition because migration 0006 only seeded dishes already present during upgrade. Do not invent nutrition figures. On the web the token is kept in the tab's sessionStorage: a refresh keeps you signed in, closing the tab signs you out.

The launcher binds the backend to loopback by default. Physical phones need LAN host/API URL/CORS and device permissions as described in the current V2 section of [RUNNING.md](RUNNING.md). Native camera/GPS code exists, but physical-device acceptance remains separate. Temporary dorm mode disables GPS with an explicit label; it still requires both confirmations and both camera photos. A passing web build does not establish iOS/Android or LAN acceptance.

## Assign work to AI and submit changes

Read AGENTS.md, FEATURE_OWNERSHIP.md, TEAM_WORKFLOW.md and use `templates/AI_TASK_TEMPLATE.md`. Review the diff, run relevant tests, and check scope:

```powershell
git fetch origin
python scripts/check_scope.py --owner food --base origin/team/development-baseline
git status --short
```

Replace the owner with `social` or `together` as appropriate. Stage only task-owned files/hunks, commit, and push your task branch, for example:

```powershell
git add -- 'apps/client/app/(tabs)/index.tsx'
git commit -m "FOOD-001: describe the completed change"
git push -u origin feature/FOOD-001-short-description
```

Open a GitHub PR targeting `team/development-baseline` during this review stage. Include the Issue/direct assignment, handoff, actual test evidence, and reviewer. Do not merge automatically. Once humans review/merge the baseline into `main`, new tasks use `main` and scope base `origin/main`. Coordinate ongoing tasks with the integrator; do not reset or force push to change the base.

## Minimum verification

Use RUNNING.md for backend pytest/Ruff and client tests/typecheck/lint. Manually inspect changed UI. Baseline integration also needs migration, multi-account, and device checks. The scope gate checks file ownership, not feature correctness.

For `Repository not found`, check the URL, invitation, and account permissions; do not change the remote to someone else's repository. If port8000/8081 is occupied, identify your own process before stopping it; never kill arbitrary processes.
