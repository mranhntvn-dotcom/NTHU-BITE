# Develop Social with Antigravity

This guide is for a teammate joining NTHU BITE. Start with your assigned Social Issue or direct task; Social already has substantial implementation. All maintained project documentation and app interface text use English.

## 1. Save the project on your computer

Install Git, Python **3.13.15**, Node.js **24.20.0**, and [Antigravity](https://antigravity.google/download). Accept the GitHub repository invitation if required, using your own account.

Open PowerShell in the folder where you want to store the project:

```powershell
git clone --branch team/development-baseline https://github.com/mranhntvn-dotcom/NTHU-BITE.git
Set-Location NTHU-BITE
git log -1 --oneline
git switch -c feature/SOCIAL-your-task-description
```

Replace `your-task-description` with the assigned task. The clone downloads all tracked project files to the `NTHU-BITE` folder. Keep the whole repository: Social depends on authentication, Food references, and Together integration. `main` currently contains an older initial snapshot; use the shared branch until the leader announces the reviewed baseline has moved to `main`.

For a faster initial download, `git clone --depth 1 --branch team/development-baseline ...` is optional. It limits history; coordinate fetching more history if review or merge requires it. Do not treat a missing merge base as a passing scope check.

Open the cloned **NTHU-BITE** folder in Antigravity. If your interface shows Projects, select **New Project → Add Folder**, select this folder, and create the project. Choose local mode to work in this checkout. See [Antigravity's official getting-started guide](https://antigravity.google/docs/getting-started).

## 2. Start the existing application

Run these commands from the repository root in PowerShell:

```powershell
python --version
node --version
python -m venv backend/.venv
& ./backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
Set-Location apps/client
npm.cmd ci
Set-Location ../..
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1 -CheckOnly
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./scripts/run-local.ps1
```

Open **http://localhost:8081** and register your own local account. Keep the launcher terminal running. Use two accounts in separate browser profiles to test friendship and audience rules. Web refresh requires signing in again. The launcher creates local environment files when missing, migrates your database to schema0007, and configures sourced venues. Your clone contains no accounts or private data from another teammate's machine.

Discover may initially have no dishes. Social questions and polls can be tested without inventing menu records. If a task needs dishes, explicitly import the labeled DEMO catalog as described in [GETTING_STARTED.md](GETTING_STARTED.md).

Phone testing requires separate LAN/API host/permissions setup. See the **Current V2 setup** in [RUNNING.md](RUNNING.md). Dorm mode intentionally skips GPS, labels test meals, and still requires both confirmations and two camera photos. Browser camera access over plain HTTP on a phone's LAN address is not equivalent to localhost on your laptop.

## 3. Give Antigravity a bounded Social task

Paste this prompt and fill in the task, acceptance criteria, and exact allowed paths from your assignment:

```text
Work on my assigned Social task in NTHU-BITE.

Task: <Issue link or exact direct requirements>
Acceptance criteria: <observable outcomes and error/access cases>
Allowed paths: <paths from the assignment and ownership map>
Owner: social. Use the current feature branch.
Use English for documentation and app interface text.

Read AGENTS.md, apps/client/AGENTS.md,
backend/app/modules/social/AGENTS.md,
backend/app/modules/auth/AGENTS.md, DECISIONS.md, ARCHITECTURE.md,
TEAM_WORKFLOW.md, docs/FEATURE_OWNERSHIP.md,
docs/features/FRIENDS-SOCIAL.md,
docs/features/SHARED-SOCIAL-TOGETHER-V2.md, and relevant handoffs.

Inspect git status and existing implementation first.
Social already includes posts, audiences, likes, comments, polls,
Friend/Follow/Block, and integration with in-app notifications.
Identify the smallest change for my task; reuse existing code.

Before editing, state affected files, dependencies, security impact,
test plan, and unresolved decisions. Follow docs/ownership.json.
Shared API/types, notification infrastructure, migrations, navigation,
design tokens, config, and auth policy need impact coordination.
Do not silently edit them or another owner's feature.

Preserve Private/Friends/Community and block rules, server authorization,
and the distinction between Friend and Follow. Community requires login.
Do not bypass auth, expand avatar readers, or publish private memories.

Implement, run relevant tests and client typecheck/lint, and inspect changed UI.
Create docs/handoffs/<TASK-ID>.md from templates/HANDOFF_TEMPLATE.md.
Prepare the PR description; report Passed/Failed/Not run accurately.
Do not push/open a PR without instruction. Do not merge, force push,
reset/clean, or mark the Issue Done.
```

## 4. Find Social code quickly

| Area | Existing paths |
| --- | --- |
| Social feed/screen | `apps/client/app/(tabs)/social.tsx` |
| Profile / login | `apps/client/app/(tabs)/profile.tsx`, `apps/client/app/login.tsx` |
| Feature components | `apps/client/src/components/ConnectionsPanel.tsx`, `AvatarEditor.tsx` |
| Social API/business logic | `backend/app/modules/social/` |
| Accounts/Profile backend | `backend/app/modules/auth/` |
| Relevant backend tests | `backend/tests/test_connections.py`, `test_auth.py`, `test_avatar.py` |
| Cross-feature regression | `backend/tests/test_social_together.py` — coordinate edits with Together owner |
| Shared integration points | `apps/client/src/api/client.ts`, `types.ts`, notification infrastructure, migrations, layouts/config |

Read shared files as needed; editing permission comes from the task and impact approval. The proposed `src/features/` extraction is not a layout to assume already exists. Do not restructure routes as part of a small Social task.

## 5. Verify and submit your task

Run relevant backend tests; run the full backend checks before baseline integration:

```powershell
Set-Location backend
& ./.venv/Scripts/python.exe -m pytest -q
& ./.venv/Scripts/python.exe -m ruff check app migrations tests
Set-Location ../apps/client
npm.cmd test
npm.cmd run typecheck
npm.cmd run lint
Set-Location ../..
git fetch origin
python scripts/check_scope.py --owner social --base origin/team/development-baseline
git diff --check
git diff
git status --short
```

Manually verify the changed behavior, errors, empty/loading states, and privacy. Use a third account for unauthorized access checks when applicable. Record exact outcomes and unrun device checks in the handoff. Shared paths flagged by scope checks require documented approval; do not alter ownership or choose a misleading base.

After reviewing the diff, stage only actual task files. For example, if only the Social screen and handoff changed:

```powershell
git add -- 'apps/client/app/(tabs)/social.tsx' 'docs/handoffs/SOCIAL-your-task.md'
git commit -m "SOCIAL: describe the completed change"
git push -u origin feature/SOCIAL-your-task-description
```

Replace example paths/names with the real task. Open a PR with base **team/development-baseline**, link the assignment/handoff, include actual checks and screenshots, and request another teammate's review. A human merges after approval. When the team adopts `main`, new tasks and PRs follow the updated base; coordinate ongoing branches with the integrator.

Never commit `.env`, passwords/tokens, databases, private photos, `.venv`, `node_modules`, or caches. If setup fails, share the exact error and version output without secrets. Do not delete a database or kill unidentified processes to bypass a failure.
