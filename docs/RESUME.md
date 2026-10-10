# Resume NTHU BITE using repository files only

1. Read root AGENTS.md, DECISIONS.md, ARCHITECTURE.md, TECH_STACK.md,
   PRODUCT_SCOPE.md, DESIGN_SYSTEM.md and TEAM_WORKFLOW.md. They are original
   documents at the repository root, despite stale docs/ links inside them.
2. Read docs/PROGRESS.md, docs/checkpoints.json, and the latest
   docs/checkpoints/<ID>.json and docs/handoffs/<ID>.md.
3. Read docs/features/LOCAL-MVP.md, docs/API.md and docs/SCHEMA.md when present.
4. Inspect actual files before editing. This folder initially has no Git repository.
   Do not require GitHub, initialize Git, merge, deploy, or replace root documents.
5. Pending decisions remain pending across restarts. Never infer approval from
   elapsed time or a recommended answer in the question UI.
6. Start only one small checkpoint at a time:
   python scripts/checkpoint.py start CP-01
7. Implement its scope, preserving existing features. Run:
   python scripts/checkpoint.py finish CP-01
   This writes command results, handoff and progress even when verification fails.
8. Review checkpoint results; an in_progress/running result means interrupted work.
   Inspect files and rerun checks; do not redo destructive actions or treat it as a pass.
9. Update checkpoint scope/notes/blockers in docs/checkpoints.json only when evidence
   changes. Regenerate progress with python scripts/checkpoint.py status.
10. Never call missing-package errors successful tests. Dependencies have not been
    installed in the restricted environment; inspect journals for latest attempts.

## Authorization and scope

The user assigned a local-first MVP directly: Expo/React Native/TypeScript,
FastAPI, SQLite/SQLAlchemy, migrations, real local auth/profile, five tabs,
Discover, Python meal planner, typed REST requests, grounded/labeled data,
tests and Windows run instructions. They later required checkpoints and handoffs
after each task. No GitHub setup, deployment or merging is requested.

## Owner decisions requested but not yet answered

- UI proposal: white #FFFFFF, near-black #17211D, green #E3F3E8,
  coral #FBE5DF, purple #EEE8FA, dark accent text, Expo vector icons,
  shared React Native components. Exact values/icons are OPEN in DECISIONS.md.
- Data proposal: opt-in synthetic, explicitly labeled Demo food records,
  invented venues/prices, no nutrition claims; alternative empty catalog.
- Social/Together: requested build covers core auth/food/planner and navigation.
  Tabs can state policy pending; full Social/Together implementation needs
  feed visibility/ordering, lifecycle/GPS/recovery/memory owner decisions.

Record explicit answers in docs/APPROVALS.md; preserve root DECISIONS.md.

## Final saved implementation state

All safe checkpoints and source are saved. Read docs/handoffs/LOCAL-MVP.md
and docs/VERIFICATION.md for consolidated actual results. SQLite v0001 is
initialized and empty in backend/data/bite.db (local ignored artifact).
The original checkpoint covered 68 passing behavioral tests; see VERIFICATION.md
for the newer authentication-fix and launcher test results. Full FastAPI/API,
Ruff and manual UI remain blocked/unverified. Strict TypeScript, ESLint and Expo
web export now passed in AUTH-FIX-01 after the user installed client packages.

Client node_modules and package-lock now exist. Backend packages remain absent;
no generated OpenAPI or working backend is claimed. Do not repeat unchanged
downloads in this session: network probes still report WinError 10013.
Continue the pending runtime gates when the environment changes. Exact Windows
commands are in docs/RUNNING.md. Never replace existing source or delete data to
make a failing check disappear.

Latest user task: fix web registration/access and create a test account with the
highest supported permissions. See AUTH-FIX-01/02/03 handoffs. The main cause is
that only Expo is running; FastAPI is not installed/running. A local launcher now
installs missing packages once, starts the API, checks browser CORS and provisions
the account through existing APIs. Run it from a normal internet-enabled user
PowerShell, not this restricted session. The account has not yet been created
against the real API. Credentials are generated locally in ignored .local;
no credentials or tokens belong in repository handoffs. No admin role exists;
additional admin capabilities were requested for clarification and remain pending.
