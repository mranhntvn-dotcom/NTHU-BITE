# SHARED-TABLE-PROFILE — Table Club and character Profile

Direct coordinated assignment, 2026-11-08. No Issue number was supplied. The
leader requested the agreed Table/Profile implementation, a temporary Internet
3D example rather than personal modeling, and a strict project-wide Python majority.
Existing branch `feature/accounts-together-reform` and mixed work are preserved.
No additional agents were launched for this slice.

## Implemented behavior

Table now opens on Explore with My plans, independent paged Inbox and a pinned
next joined meal. Python filters membership, privacy, date, canteen and meal before
pagination. My plans retains ongoing attendance windows and has past/cancelled
history. Cards open details with host, place, time, seats and note. Join explains
member-chat access; join/leave/cancel/attendance confirmations retain existing
atomic capacity, retry, block/restriction and self-declaration rules. Creation is
venue → date/time choices → people/optional title/note. Failed requests retain
the draft and identical create key. Matching remains separately reachable.

Profile has compact identity, a secondary CP badge, character stage, Wardrobe,
Edit profile (including photo avatar), connections, About/Collection/Memories,
and private My meals/Activity. My meals is the actual journal. Layout preview
hides owner-only controls, posts, food passport, journal and activity; it is not a
simulation of every visitor's permissions. Actual other-person screens enforce
canonical access and use the gated saved-character endpoint. No sharing policy
was changed and no private journal/stat endpoint gained a target user parameter.

The example rotates by drag or accessible buttons and offers three allowlisted
sample palettes and poses. Wardrobe supports preview/save/cancel/restore and
revision conflict recovery. Python chooses allowed items and locks equip writes.
A locally bundled CC0 RobotExpressive GLB (463,988 bytes) replaces no personal
photo avatar. It has no external buffers/textures/decoder dependency. A bundled
screenshot works when 3D is disabled or loading fails. Rendering is on demand and
unmounts when the route loses focus. Web GSAP handles panels/cards/dialogs;
native uses the existing Reanimated adapter and honors reduced motion.

**Deliberately deferred:** personal modeling/face reconstruction and real NTHU
uniform or collectible garment geometry. The three samples recolor the example;
they are not fabricated earned outfits. There is no payment or reward economy.

## Files and integration

- `apps/client/src/components/TableLobby.tsx`, Profile and Person routes: UI flows.
- `apps/client/src/avatar/*`, `assets/avatar/*`, `src/api/character.ts`: model,
  local provenance/static fallback, wardrobe and typed transport integration.
- `src/components/BitePhoto.tsx`: optional thumbnail action reuses protected
  image loading without nesting photo buttons inside post buttons.
- `src/api/parties.ts`: additive query/overview/detail support; prior calls work.
- `backend/app/modules/together/parties.py`: membership/time filters and details.
- `backend/app/modules/club/wardrobe.py`, migration `0015`: persisted appearance.
- Main/router metadata, client health, local migration/import/test/start helpers
  align to head 0015. Existing migration history and data are retained.
- Metro adds GLB without removing Expo defaults; lockfile includes Three.js/R3F,
  Expo GL/asset and development Three.js types. No remote service is required.
- `scripts/source_metrics.py`, `check_character_asset.py` and tests provide useful
  source inventory and asset/provenance validation without generated Python padding.
- Feature/API/schema/design/architecture/dependency docs and OpenAPI are updated.
  Draft PR: `docs/archive/prs/PR_TABLE_PROFILE.md`.

Migration 0015 adds `character_profiles`: owner FK primary key, model_id,
appearance JSON, revision >=1 and updated_at. It is additive and forward-only.
The original database remains at its original revision. No merge/push occurred.

## Verification

Evidence is under ignored `.cache/table-profile/`:

- Backend: **288 passed**; one upstream Starlette/AnyIO deprecation warning.
- Client: **63 passed**, TypeScript and ESLint pass.
- Python scripts: **34 passed, 3 skipped**; skips require Windows PowerShell.
- Bundled GLB header/chunks/buffer ranges/poses/material/license/hash validation passes;
  malformed containers and external URIs are rejected in tests.
- Web and Android exports pass. Android export verifies native import/bundle
  boundaries; **physical Android/iOS rendering was not run**.
- `e2e/table-profile.mjs`: seven gates in reduced and normal motion, real disposable
  FastAPI/SQLite. Covers creation, join, Inbox/chat, GLB/WebGL, outfit persistence
  after re-login, draft cancellation, private destinations, layout preview,
  static mode and forced asset-load failure. Model screenshots were inspected.
- Existing `e2e/club.mjs`: **8 gates pass**, including all five tabs at
  320/390/768/1280/1440 px without document overflow or page errors. The
  navigation/create selectors now match the implemented flows.
- Live TCP/Metro check **passes** using the existing synthetic demo account:
  login, rendered 3D Profile and Table navigation; no page errors. Evidence:
  `.cache/table-profile/live-check.json`. Browser transport tests alone do not
  exercise TCP/CORS.
- Social/Together scope commands against `origin/main` return nonzero for the
  pre-existing mixed/shared tree (4,688 changed paths at this checkpoint). No
  exemption, ownership change or misleading base was used to hide it. Split
  reviewed work into feature PRs before integration.
- Task-path whitespace check passes. Whole-tree `git diff --check` reports
  existing CRLF/trailing-whitespace changes in unrelated skill files; these were
  preserved rather than reformatted.

## Python scope and limits

`python3 scripts/source_metrics.py --output .cache/table-profile/source-metrics.json`
counts maintained first-party code across the repository: server, client,
tests/e2e, scripts, prototypes and authored video source, including HTML/CSS/shell.
It excludes environments, dependencies, skills, generated exports, binary assets
and prose. Source inventory records paths, languages, nonblank lines and bytes.
At this checkpoint: **16,018 / 26,407 nonblank lines = 60.66% Python**;
**724,597 / 1,865,927 source bytes = 38.83% Python**. These are different metrics.
The >50% line requirement is met; coursework compliance is **not established**
without the TA's definition, especially if byte weighting/application-only code
is used. No artificial padding or deletion of authored source was used.

## Running preview and preservation

- Web: http://localhost:8081
- API health: http://127.0.0.1:8000/api/v1/health, schema 0015.
- Preview: `.local/table-profile-preview-20261108T052648Z/`, selected by
  `.cache/table-profile/preview-path.txt`; includes a private pre-upgrade backup.
- Previous `.local/club-preview-20261107T194828Z/` remains at 0014.
- Original `backend/data/bite.db` remains unchanged at 0012. Original SHA256
  `80424087dd446cb525657a0d5392a3b3acdcd955e945f75f9d8c97f87c26fb8b`.
- Every previous preview table/row was compared to the migrated copy and matched;
  original and copied private media were retained. No DB/media is committed.
- Runtime: Python `/tmp/bite-club-resume-py/bin/python`; Node
  `/tmp/node-v24.20.0-linux-x64/bin`. These temporary runtime paths are session-local.

Open follow-up: device acceptance, real garment art, confirmed course grading
formula and normal shared-file/team PR review. No current overall MVP completion
percentage, third-party approval or production readiness is claimed.
