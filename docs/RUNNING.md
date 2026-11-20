# Run NTHU BITE locally

Stack: Expo / React Native (exact versions in `apps/client/package.json`), Python FastAPI
and SQLite. The schema head is the highest `backend/migrations/versions/vNNNN_*.py`.
Use the exact runtimes in `.python-version` and `.nvmrc`. Install backend packages
from `backend/requirements.txt` and client packages using `npm ci` in `apps/client`.
The application requires no cloud service; Bibi defaults to local parsing.

## Linux / macOS

From the repository root, create a usable environment if this clone lacks one:

```bash
python3.13 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
cd apps/client
npm ci
cd ../..
```

On a dual-boot clone where `backend/.venv` is a Windows venv, use a repo-root `.venv`
instead (`python3.13 -m venv .venv`; the Makefile picks it up automatically). On NTFS mounts
create it with the default symlinks, not `--copies` (uv-managed Python cannot find its stdlib).

Do not recreate an existing working environment or overwrite `.env`. Copy the
example environment files only when absent. With a current local database:

```bash
make dev
```

The launcher verifies the selected database before starting, checks occupied
ports, then starts the API at http://localhost:8000 and web at
http://localhost:8081. It does not upgrade/reset your database. It fails before
claiming the app is ready if backend health fails. Development uses live reload.
A different Python environment can be selected explicitly:

```bash
BITE_PYTHON=/absolute/path/to/python make dev
```

For an isolated database copy, provide absolute paths without editing `.env`:

```bash
DATABASE_URL=sqlite:////absolute/path/to/bite.db \
MEDIA_DIRECTORY=/absolute/path/to/private_media \
BITE_PYTHON=/absolute/path/to/python make dev
```

## Database setup and upgrades

Check `python -m alembic current` against that head before starting. A fresh empty clone can initialize its own database
with `python -m alembic upgrade head` from backend. Before upgrading saved data,
stop its own server, select the intended database and use the backup/preservation
helper `scripts/migrate_local.py` from backend with the configured environment.
Never delete a DB to resolve a version mismatch. The old Club, Table/Profile and
Profile-banner preview copies under `.local/` were removed on 2026-11-11; backups of
the main database stay in `.local/db-backups/`.

Import `docs/data/demo-catalog.json` explicitly with the existing
`app.modules.food.import_catalog` module only when illustrative data is wanted.
The import is insert-only and refuses occupied IDs. Demo prices/nutrition are
not verified campus facts. Private images must remain outside public assets.

## Windows

Follow [Getting started](GETTING_STARTED.md) for the matching Python/Node setup.
Use `scripts/run-local.ps1 -CheckOnly` first; normal startup supports the explicit
backup/migration workflow. Its occupied-port check never kills unknown processes.
Do not apply historical PID or schema instructions from archived reports.

## Verification

```bash
make test        # disposable Python/API tests, script tests, Ruff, Node tests, types and lint
make lint
make check-db    # read-only check of the default saved DB; does not upgrade it
```

`make test` does not require a personal database. Use `npm run export:web` from
apps/client for a build. `scripts/startup_smoke.py` tests real HTTP on disposable
data; `apps/client/e2e/demo-journey.mjs` uses a disposable real FastAPI stdio bridge and
an exported app. See [Verification](VERIFICATION.md) and current task handoffs
for actual results. Browser output is not native device acceptance.

## Phones, camera and location

Native phones need the backend LAN address, matching CORS origins and explicit
camera/location permission. Loopback web works with camera; plain HTTP LAN may
not provide camera permission. Do not expose a local demo publicly.
`TOGETHER_GPS_ENABLED=false` is the approved labeled dorm test mode: historical
provenance remains intact and neither it nor party attendance proves presence.
Rebuild native development clients after changing native dependencies/plugins.

## Demo data

With the backend running, `.venv/bin/python scripts/demo_photos.py` downloads licence-safe food photos from Wikimedia Commons (credits in `backend/data/demo-photos/CREDITS.md`; coloured placeholders if offline). Then `.venv/bin/python scripts/seed_demo.py` creates twelve `demo.*` accounts ("Demo account ·" bios) with 3D avatars, profile photos, about 30 posts, likes, comments, votes, chats, two group chats, five open tables and logged meals, all through the local API. Re-running creates nothing new. Passwords live in `.local/demo-accounts.json` (git-ignored) and are never printed.

Optional live bots: `.venv/bin/python scripts/demo_bots.py` (Ctrl+C to stop; `--no-ambient` disables the timed posts) makes the demo accounts react to real users through the local API only: likes, comments and votes on new posts, friend/follow accepts, direct-message replies, joining a new table and welcoming people at their tables (a second seated demo member then says hello), and replying in a table chat when a real user writes there (one reply per real message, at most 4 per table chat per 10 minutes). It refuses non-local APIs and keeps its memory in `.local/demo-bots-state.json` (git-ignored) so a restart never repeats a reaction. Start it before the demo; events that happened before the first start are ignored. Start the bots at least 70 s after `scripts/seed_demo.py` because of the 10 logins/IP/minute auth limit.

Pitch database (separate from `backend/data/bite.db`, which these commands never open):

```bash
scripts/pitch.sh reset   # recreate backend/data/pitch.db (migrations + real menus) and its media/bot state
scripts/pitch.sh start   # backend + web on pitch.db; keep running (Ctrl+C stops both)
scripts/pitch.sh seed    # in a second terminal: photos if missing, seed, 70 s wait, then live bots
```

The first `seed` takes a few minutes because of the 10 logins/min auth limit. In live mode the bots greet each new real account (two message requests and a follow within 15-40 s), open a public table every 3-5 min (at most 3 of their own open at once; 8 per run) that other bots join over 20-60 s, and post fresh ambient photos. Bot memory for the pitch lives in `.local/pitch-bots-state.json`; `reset` deletes it.

## Troubleshooting

- Wrong schema: select the correct database; back it up before an explicit upgrade.
- Missing Python packages: verify BITE_PYTHON and the installed environment.
- Node mismatch: select the version pinned by `.nvmrc`; do not rewrite the lockfile.
- Occupied ports: identify the current process before stopping it.
- Empty catalog: import supplied data or explicitly labeled demo data; do not invent menus.
- Browser refresh: web sessions live in the tab's sessionStorage; a refresh keeps you signed in, closing the tab signs you out.

[Historical run notes](archive/reports/RUNNING-before-club-refinement.md) preserve
older observations and commands as evidence, not current setup guidance.
