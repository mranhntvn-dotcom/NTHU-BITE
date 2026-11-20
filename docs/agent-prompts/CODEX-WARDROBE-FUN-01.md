# CODEX-WARDROBE-FUN-01 — Fun wardrobe, batch 1: printed tees, NTHU collab, food hats

**Owner:** Codex. Leader approved the fun-wardrobe list on 2026-11-20. **Branch:** given with the worktree. Do not commit, push or merge.

**Depends on:**
- CODEX-BLENDER-01: use its finishing stage for every new mesh.
- BRIEF-QUEST-01: the daily-shop pool and the prices live in `backend/app/modules/progression/rules.py`.

The lead starts this brief only after both are merged into your base.

## Rules
- Original names only. **No real logos, brand names or character names**; characters are "inspired by" with our own names. (The repo already does this, for example "Black Swordsman".)
- NTHU text and Chinese text are fine; use the existing `print_image` texture pipeline (`scripts/avatar/textures.py:159`).
- Items work on **both** bodies unless the catalog marks them as body-set specific.
- Every item gets a catalog entry, a regenerated icon (item-only renderer), and an unlock rule.

## Batch 1 items
**Printed tops.** These need a new print texture on existing meshes, not a new mesh.
1. Tee: "404: LUNCH NOT FOUND" (monospace, two lines)
2. Tee: "RICE IS LIFE" with a small rice-bowl glyph
3. Tee: "BUBBLE TEA ADDICT" with a cup glyph
4. Hoodie: "I SURVIVED FINALS"
5. Hoodie: "清華 NTHU" in a university-sweater style (purple and white)
6. Varsity: "TSING HUA 1911" chest text
7. Tee: "SHUIMU REGULAR"
8. Tee: "FENGYUN NIGHT SHIFT"

**New accessories (hat slot / `accessory`).** These need new meshes made through the Blender finishing stage.

9. Chef hat
10. Bubble-tea hat: a cup-shaped beanie with tapioca pearls
11. Steamed-bun (bao) hat
12. Round glasses: a second glasses style

## Unlocks (add to `rules.UNLOCKS` and the daily-shop pool)
| Rarity | Items | How |
|---|---|---|
| Common | 1, 2, 3, 7 | daily shop, 60 coins |
| Rare | 4, 8, 12 | daily shop, 120 coins |
| Epic | 5, 6 | quest/level reward: level 4 and level 8 |
| Epic | 9 | "Table host" achievement tier 1 (host one table) |
| Epic | 10, 11 | daily shop, 240 coins |

New items must not change who can wear the current free items.

## Acceptance
- Every new item is selectable in the Studio, renders on both bodies in Idle and one other clip, and has an item-only icon in its best colour.
- The catalog, client and backend tests pass:
  - `.venv/bin/python -m pytest -q backend/tests`
  - `cd apps/client && PATH=<repo>/.venv/bin:$PATH npm test && npx tsc --noEmit`
- `compare_glb.py` shows only additions (new meshes/materials). Nothing existing is renamed or removed.
- The GLB size and triangle limits still hold.
- Contact sheet of the 12 new icons, plus one render of a full outfit per body, in the handoff.

## Allowed files
- `scripts/avatar/textures.py`, `scripts/avatar/wardrobe.py`, `scripts/avatar/blender/*.py` (new accessory meshes)
- `backend/app/modules/club/avatar_catalog.py` (new entries only)
- `backend/app/modules/progression/rules.py` (UNLOCKS, shop pool only)
- `apps/client/assets/avatar/*` (regenerated GLBs, icons, manifest), `apps/client/src/avatar/icons.generated.ts`
- `backend/tests/test_avatar*.py`, `backend/tests/test_progression*.py` (extend)
- `docs/handoffs/WARDROBE-FUN-01.md` (new)

## Stop if
- An accessory needs a new attachment joint or a client renderer change.
- Any existing item would become locked.

## Handoff
`docs/handoffs/WARDROBE-FUN-01.md`. Batch 2 (character-inspired sets: "Ninja Runner", "Straw Hat Captain", "Pocket Trainer", "Plumber Bro", "Wizard Student"; and backpack, headphones, scarf, NTHU tote, handheld bubble tea) follows in `CODEX-WARDROBE-FUN-02` after review.
