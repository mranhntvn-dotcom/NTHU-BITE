# CODEX-AVATAR-SPECIAL-FACES — Wire the Special faces and eye colours into the catalog

**Owner:** Codex (gpt-6.2-sol, high). Direct leader assignment 2026-11-19. Run **after** `CODEX-AVATAR-HEX-COLORS` is merged.
**Tree:** only the worktree you were started in. Do not commit, push or merge.

## What changed in the assets (Claude, committed in `5ece31b`)
- Five new face meshes on both bodies: `Face_sorcerer`, `Face_curse_king`, `Face_vessel`, `Face_black_swordsman`, `Face_flash_knight` (atlas row 3).
- `Acc_curse_marks` mesh was **removed**: Curse King's markings are drawn into `Face_curse_king`.
- All five Special hair meshes were rebuilt (same names).

## Acceptance
1. Catalog faces gain the five Special faces with labels "Sorcerer", "Curse King", "Rookie", "Swordsman", "Knight", collection `special`, body set: boy for the first four, girl for `flash_knight`. Append-only ordering and code compatibility kept.
2. A Special preset applies the **whole character**: hair style + colour, face, eye colour, skin tone, clothing and accessories (leader: "the outfit must come with the skin colour and the face"). Eye colour as a swatch if one exists, otherwise a hex value (hex support is merged). Skin uses the existing `tone_N` swatches.
   | Preset | Face | Eyes | Skin |
   |---|---|---|---|
   | Blindfold Sorcerer | `sorcerer` | `#4FB3F2` | `tone_1` |
   | Curse King | `curse_king` | `#B3202E` | `tone_1` |
   | Rookie Sorcerer | `vessel` | `#6B3A2A` | `tone_2` |
   | Black Swordsman | `black_swordsman` | `#2A2228` | `tone_1` |
   | Lightning Knight | `flash_knight` | `#8A6A3C` | `tone_1` |
   Undo in Studio must restore the previous face, eyes and skin too.
3. The `curse_marks` accessory is retired: not offered in Studio or presets; saved looks that still contain it load without error (drop it on read) and new saves reject it with a plain 422 message. Keep code decoding of old outfit codes that reference it (drop on decode).
4. Tests updated/added; all suites pass.

## Allowed files
`backend/app/modules/club/**`, `backend/tests/` (avatar/club/outfit tests), `apps/client/src/avatar/**`, `apps/client/src/api/character.ts`, `apps/client/tests/avatar-*.test.mjs`, `docs/API.md`/`docs/SCHEMA.md` avatar sections, `docs/handoffs/CODEX-AVATAR-SPECIAL-FACES.md`.

## Checks
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm run lint && npm test`
