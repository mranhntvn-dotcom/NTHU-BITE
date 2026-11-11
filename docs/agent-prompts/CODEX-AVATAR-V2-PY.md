# Codex task — SHARED-AVATAR-V2 (Python/server + generated assets)

You are Codex, Python assistant to the lead agent (Claude Code) on NTHU BITE. Leader-approved
direct assignment, 2026-11-08, no Issue ID. Claude Code edits the client at the same time in
the same working tree.

## Read first
1. `AGENTS.md`, top of `DECISIONS.md`.
2. **`docs/features/SHARED-AVATAR-V2.md` — binding contract. Implement exactly.** Ambiguity →
   smallest compatible interpretation, recorded under "Deviations" in your handoff.
3. Your previous work: `docs/handoffs/SHARED-AVATAR-LOBBY-PY.md`, `scripts/avatar/*`,
   `backend/app/modules/club/avatar_catalog.py`, `wardrobe.py`, `scripts/check_character_asset.py`,
   `backend/tests/test_avatar_v1.py`, `backend/tests/test_party_lobby.py`.

## Workspace rules
- ~430 pre-existing uncommitted team changes. Do NOT commit, stash, reset, checkout, switch
  branches, reformat unrelated files, or delete files you did not create. No push/PR/network.
- Allowed paths only:
  - `scripts/avatar/**`, `scripts/check_character_asset.py`, `scripts/test_avatar_asset.py`
  - `apps/client/assets/avatar/bite-avatar-v2-*.glb`, `bite-avatar-v2.json`, `apps/client/assets/avatar/icons/**`
  - `apps/client/src/avatar/icons.generated.ts` (generated file only)
  - `backend/app/modules/club/avatar_catalog.py`, `wardrobe.py`, new `backend/app/modules/club/outfits.py`
    (+ router registration in `backend/app/main.py` only if a new router is needed — one line)
  - `backend/tests/test_avatar_v2.py`, `backend/tests/test_outfits.py` (new); update
    `test_avatar_v1.py` / `test_party_lobby.py` only where v2 legitimately changes responses
  - `docs/API.md`, `docs/openapi.json` (regenerate via `scripts/export_openapi.py`)
  - `docs/handoffs/SHARED-AVATAR-V2-PY.md` (new)
- Keep the v1 asset files in place (client may still reference them until it switches).
- No new dependencies (stdlib + Pillow). English everywhere.
- Python: use `/tmp/bite-table-profile-acceptance-py/bin/python` (Linux venv; the repo's
  `backend/.venv` is a Windows venv).

## Deliverables
1. **Generator v2** (`scripts/avatar/`, refactor freely): two chibi bodies, skeleton with
   attachment nodes, face decal textures (4 expressions; big eyes with highlights,
   eyebrows, blush — readable at 100 px), 6 hair styles, layered garments with real
   silhouettes (hood/drawstrings/pocket on hoodie, collar+zipper on jacket, flared skirt/
   dress, gown with stole), front/back NTHU prints, outline hulls, 4 clips incl. `Sit`.
   Smooth normals, rounded friendly shapes, no z-fighting between layers at morph 0/50/100.
   Deterministic bytes; `--out` refuses overwrite without `--force`.
   Also render the item/face/hair **icons** with Pillow and write `icons.generated.ts`.
2. **Asset checks**: extend `check_character_asset.py` + `scripts/test_avatar_asset.py` for
   v2 (names/materials/morphs/clips/bones/attachments/outline pairs/budgets/manifest hash),
   plus a geometric test that each morph moves vertices by a visible amount (e.g. width 0→100
   changes body bounding width ≥ 15 %, head ≥ 15 % head height, proportions ≥ 10 % leg length)
   and that outer layers enclose inner layers at sampled torso points.
3. **Catalog + validation v2** (`avatar_catalog.py`): v2 models, rules, defaults, v1→v2 and
   robot→v2 conversion on read and PUT, public view without `height_cm`, `public_appearance`
   used by the lobby returns v2.
4. **Outfits** (`outfits.py` or inside `wardrobe.py`): 3 slots stored in the profile row,
   code encode/decode with version + checksum, endpoints per contract, BEGIN IMMEDIATE writes.
   Saved outfits never leak through `/club/avatar`, `/club/avatars/{id}` or the lobby.
5. **Tests**: catalog shape; defaults (white tee/shorts/sneakers); each rule (dress xor
   top+bottom, slot/color ids, accessories must be empty); 409; v1 row/robot row conversion;
   public `height_cm` null; outfits CRUD, 3-slot bound, name bounds, code round-trip for many
   random valid outfits, tampered/unknown/oversized code → 422, codes contain no height,
   another user's outfits never visible; lobby returns v2 appearances.
6. **Docs**: API.md hunks, regenerated openapi.json, handoff with real results.

## Checks to run and report (never claim unrun checks)
```
PY=/tmp/bite-table-profile-acceptance-py/bin/python
$PY -m pytest backend/tests -q
$PY -m pytest scripts/test_avatar_asset.py -q
$PY -m ruff check backend/app backend/tests scripts/avatar scripts/check_character_asset.py
$PY scripts/avatar/generate_avatar.py --out <scratch> twice → byte-identical
$PY scripts/check_character_asset.py <each v2 glb>
```
Also save 6 preview renders if you can produce them with Pillow (orthographic silhouettes
are fine) under `.cache/avatar-v2/` for the lead to inspect.

## Finish
Short summary: files, deviations, test counts, GLB sizes/triangles, anything the client must
adapt. Do not commit.
