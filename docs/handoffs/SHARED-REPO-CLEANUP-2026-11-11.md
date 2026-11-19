# SHARED-REPO-CLEANUP-2026-11-11 Handoff — lighter tree and agent reading guide

**Owner:** leader (direct request, no Issue number)
**AI agent used:** Claude Code
**Branch:** `feature/accounts-together-reform` (uncommitted, mixed with ongoing work)
**Date:** 2026-11-11
**Status:** Ready for review

## Summary

The leader asked for the whole project to be reorganized, unneeded files removed,
and guides written so agents spend fewer tokens. No source code, migration,
database, ownership rule or authored deliverable was deleted.

## Disk cleanup (ignored local state): 3.1 GB → 1.6 GB

Ran the leader-approved list from [2026-11-09 cleanup](../maintenance/2026-11-09-cleanup.md):
`.local/trash-2026-11-09`, the prunable `lead-social` worktree (source archived in
`.local/archive/`) plus `git worktree prune`, three `.local/*-preview-*` folders, SDK 55
`node_modules` copies, `apps/client/artifacts` web export, the ffmpeg binaries and zip in
`artifacts/proposal-showcase-interactive/tools/`, the Expo web cache, `__pycache__`,
`.pytest_cache` and `.ruff_cache`.

**Change to the approved list:** `.cache/avatar-v3`, `.cache/avatar-v3-textures` and
`.cache/avatar-lobby` were kept (cited by the active avatar handoffs), as was `.cache/codex`.
`.local/cleanup-2026-11-09.sh` was deleted, because running it again would remove those caches.

Kept: `.venv`, `node_modules`, `backend/data` (database and media), `.local/db-backups`,
`.local/backups`, `.local/archive`, `.local/inputs` and the proposal deliverables.

## Repository reorganization

| Before | After |
|---|---|
| `docs/PROPOSAL*.md` (8), `docs/proposal-speaking/`, root `proposal.png` | `docs/proposal/`, `docs/proposal/speaking/` |
| `docs/PR_PROFILE_*`, `PR_TABLE_PROFILE*`, `PR_SHARED_CLUB` (6 finished drafts) | `docs/archive/prs/` |
| root `IMPLEMENTATION_REPORT.md` (2026-10-18) | `docs/archive/reports/IMPLEMENTATION_REPORT-2026-10-18.md` |
| root `NTHU-VJ-01.jpg`, `NTHU-VJ-01-back.jpg` | `Refs/` |
| `docs/superpowers/plans/` | `docs/plans/` |
| empty `docs/reports/`, `data/`, `apps/client/.local/` | removed |
| 27 untracked video and ElevenLabs skills in `.agents/skills/` | `.local/archive/agent-skills-media/` ([inventory](../maintenance/PROJECT_SKILLS.md)) |

Links were rewritten automatically in every Markdown, Python and JSON file outside
`docs/checkpoints/` (historical generator output, left unchanged). A full relative-link
scan finds one broken link, and it predates this cleanup:
`docs/meetings/2026-10-23-account-together.md` → the removed `TogetherHub.tsx`.
`docs/proposal/speaking/build_documents.py` (`parents[2]`) and `print_pdfs.cjs` (`../../../`)
were adjusted for their new depth. `docs/PR_DESCRIPTION.md` stays in place because
`scripts/checkpoint.py` writes to it.

## New agent guides

- [docs/AGENT_CONTEXT.md](../AGENT_CONTEXT.md): code map, what to read for each task type,
  files to skip, commands and rules for writing short docs.
- [docs/handoffs/INDEX.md](INDEX.md): every handoff, grouped as active, superseded, by
  feature, proposal or early checkpoint.
- Root `.ignore`: hides generated, binary and historical files from `rg` and Grep.
  It cuts the searchable files from 600 to 497. Override with `rg --no-ignore-dot`.
- `AGENTS.md`: added a short "Read efficiently" section. The required checklists are unchanged.
- `docs/README.md`: links to the guides and the new proposal location.

## Actual tests and results

- `backend: pytest -q`: 472 passed
- `apps/client: npm run typecheck`: passed
- `pytest scripts`: 75 passed, 3 skipped, 5 failed. The failures existed before this cleanup:
  `scripts/test_source_metrics.py` expects `apps/client/assets/avatar/RobotExpressive.glb`,
  which the avatar v3 rebuild removed.
- Not run: ESLint, node tests, e2e, manual UI (no source changes)

## Follow-up approved by the leader ("tôi duyệt, thay đổi đi")

- `docs/RUNNING.md`: hardcoded Expo/schema versions replaced by pointers to `package.json`
  and the highest migration; the removed preview-database sentence was corrected.
- `scripts/check_character_asset.py`: reduced from the retired v1/v2 checker to a GLB
  container check (embedded buffer, no external URIs, 10 MB budget as in `scripts/avatar/build.py`).
  `scripts/test_source_metrics.py` now checks `bite-avatar-boy.glb` and `bite-avatar-girl.glb`.
  `pytest scripts`: 81 passed, 3 skipped. Ruff passes on both files.
- `write-swift` skill archived to `.local/archive/agent-skills-media/` (14 skills remain).
- Commits: split by area (tooling, backend, avatar pipeline, client, docs). Not pushed.
  `Refs/1-4.jpg`, `model.jpeg` and `model2.jpeg` stay uncommitted: their source is not recorded.
