# SHARED-PROFILE-BANNER — full-page Profile and uploaded wallpaper

**Owner:** Coordinated Social / shared navigation, media and schema  
**Agent:** Codex; no additional agents or long skill workflow  
**Branch:** Existing `feature/accounts-together-reform`; direct task, no Issue ID  
**Date:** 2026-11-08  
**Status:** Local implementation verified; ready for human review

## Summary

Profile starts at the top with a full-width banner and app-colored background.
The rounded green member box is removed. A functional fade ends through the name
area, the photo avatar is larger, and actual Following/Followers/received Likes
are visible. Following/follower totals open their actual connection lists.
A compact example character remains on the right, with Wardrobe and existing
privacy/achievement/activity flows retained. Wide web uses a 220px left rail
from 1000 CSS px; narrower/zoom-reduced viewports use the bottom bar. Route keys,
unread indicators and keyboard/touch access are preserved.

Profile options → Change banner opens the original-file picker. JPEG/PNG/GIF/
MP4/WebM files are previewed locally; Save is explicit. GIF/video becomes a muted
H.264 loop with a JPEG poster. Source audio/metadata is stripped locally. Input
is bounded to 5 MB, animation to 15 seconds and 4K dimensions; GIF frame/pixel
budgets, bounded jobs, timeouts and per-account limits protect the local server.
Save/cancel/remove/reload-on-conflict are functional. Existing profile permissions
protect descriptors and bytes; removed/replaced versions stop resolving.
Motion pauses on background/offscreen/preview and static posters support reduced
motion or playback failure. Other-person profiles can display an allowed banner.
The example model still is now transparent, removing its old green backdrop.

## Files and shared impact

- Profile route, Person banner reader, tab layout and BiteTabBar: full-page
  presentation, social totals, left/bottom rail and banner integration.
- `src/profile/*`: picker/editor, gradient surface, protected media lifetimes,
  platform video adapters and native cache-file cleanup.
- `src/api/presentation.ts`, API facade: typed descriptors/totals/media and a
  45s timeout for banner normalization only; existing transport/auth is reused.
- `club/presentation.py`, `club/banner_media.py`: owner revisions, versioned
  protected files, bounded local normalization and safe cleanup.
- Social interface: actual totals from active follows/received post likes,
  excluding blocked/restricted relationships. No duplicate score/like table.
- Forward-only migration 0016 adds `profile_banners`; main/metadata/client health
  and local migration/import/start/test helpers align to the new head.
- SDK 55 gradient/video/filesystem/document-picker packages, expo-video config
  plugin and pinned imageio-ffmpeg support the assigned feature. Existing client
  dependency versions are unchanged. No cloud/provider/key is required.
- API/schema/OpenAPI/design/architecture/dependency/run docs and browser checks
  updated. PR draft: `docs/archive/prs/PR_PROFILE_BANNER.md`.

Original account/session/photo privacy policy is retained. Own social totals do
not create a public analytics endpoint. Main Profile preview keeps owner-only
analytics/posts/journal hidden. The personal 3D model and real NTHU garment assets
remain deferred; samples are explicitly examples, not earned uniforms.

## Actual checks

Evidence: ignored `.cache/profile-banner/`.

- Full backend: **292 passed**, one upstream Starlette/AnyIO deprecation warning.
  Final response metadata also passes the **4 banner API tests**.
- Client: **63 passed**; TypeScript and ESLint pass without warnings.
- Scoped Ruff passes for new backend/banner tests/migration and Social interface.
- Scripts: **34 passed, 3 Windows-only skips**.
- Web and Android exports pass. Physical Android/iOS/video/GPS acceptance was
  **not run**; export is not device acceptance.
- Banner browser: **6 gates pass** with real disposable FastAPI/SQLite and the
  actual file picker. Image/GIF/MP4, save/cancel/re-login, real counts, playback,
  pause/resume, reduced-motion poster, remove and responsive rail are exercised.
- Table/Profile browser: **8 gates pass**, including wardrobe, actual bio/badge,
  menu access, 100–200% equivalent CSS sizes, 320/390px and forced GLB failure.
- Club browser: **8 gates pass** across all five tabs at
  320/390/768/1280/1440px without document overflow or page errors.
- Browser API tests use real FastAPI over stdio; they alone do not test TCP/CORS.
  The separate live Metro/TCP check passes: existing synthetic-account login,
  schema 0016, top banner, real totals, 3D, editor entry and left/bottom navigation.
- Uploaded movie copying initially failed across `/tmp` and the mounted media
  filesystem. It now streams into uniquely created destination files; API tests
  reject cross-device rename to guard the regression. No error is hidden.
- Final desktop/mobile/banner screenshots were inspected. Temporary rendering
  diagnostics are absent. Original DB SHA and all 44 older media files are preserved.
- Social scope check against origin/main returns nonzero for the existing mixed/
  shared tree (4,710 paths at the check). No exemptions, owner changes or deceptive
  base were used. Split and review the working tree before integration.

## Runtime and preservation

Web: http://localhost:8081. API: http://127.0.0.1:8000/api/v1, schema 0016.
The current private copy is `.local/profile-banner-preview-20261108T064826Z/`,
selected by `.cache/profile-banner/preview-path.txt`. Its private pre-upgrade
0015 backup is under `backups/`. All older rows were compared at cutover.
Original `backend/data/bite.db` remains unchanged at0012; previous Club0014 and
Table/Profile0015 preview directories remain intact. No DB/media/env is committed.

Use Python `/tmp/bite-club-resume-py/bin/python` and Node
`/tmp/node-v24.20.0-linux-x64/bin` for this session. Fresh machines follow
`docs/RUNNING.md` and install both updated dependency manifests before startup.
Do not run default migration commands against the original database.

## Saved progress and next work

Current project report: `docs/reports/PROJECT-STATUS-2026-11-08.md`.
Machine snapshot: `docs/checkpoints/PROJECT-STATUS-2026-11-08.json`.
Resume instructions: `docs/RESUME.md`. The report records a local source archive
and exact Python metrics. Source remains uncommitted in the mixed branch; no
push, merge, deployment, human review or Issue Done state is implied.

Next: human visual acceptance, physical-device/LAN/GPS/video checks, real garment
art when assigned, TA metric confirmation, scoped reviewed integration and a
clean reproducible release candidate for the 24 November pitch.
