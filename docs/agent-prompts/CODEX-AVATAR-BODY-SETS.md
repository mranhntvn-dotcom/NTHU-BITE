# CODEX-AVATAR-BODY-SETS — Hair, clothes and random by body, accessories, special outfits

**Owner:** Codex (gpt-6.2-sol, high). Direct leader assignment 2026-11-19, no GitHub Issue.
**Partner:** Claude builds the 3D meshes for five special outfits in `scripts/avatar/` and the GLBs (contract below). You do the catalog, validation and app wiring. Do not edit `scripts/avatar/**` or the GLBs.
**Branch / tree:** work only in the worktree you were started in. Do not commit, push or merge.

## Goal (leader's words)
"In the 3D avatar, Randomize and choosing hair and outfits should follow the body, i.e. the boy or the girl model." Plus: enable accessories and wire five special outfits.

## Facts (verify)
- Catalog: `backend/app/modules/club/avatar_catalog.py` (`HAIR_STYLES` and `FACES` carry `set: 'boy'|'girl'`; `ITEMS` have no set; `ACCESSORIES = []`; `AvatarLook.accessories` is `Field(max_length=0)`).
- Client: `apps/client/src/avatar/studio/catalog.ts` (`randomLook`, `wear`, `wearAccessory`, `studioCategories`, style sets grouped by `set`), types in `apps/client/src/api/character.ts` (accessory points `head|face|neck|back|waist|hand|tail`).
- Tests that pin catalog behaviour: `apps/client/tests/avatar-studio-*.test.mjs`, backend tests under `backend/tests/` that mention avatar/club.
- Read `docs/handoffs/SHARED-AVATAR-V3.md` and `DECISIONS.md` first. Rule: original designs and names only.

## Acceptance
1. Every hair style and clothing item has a body set: `boy`, `girl` or `both` (e.g. skirts and the dress → girl; trousers, shorts, tees, hoodies, jackets, shoes → both unless clearly one body). Faces already have sets.
2. The Avatar Studio shows the current body's set first and hides the other body's set behind a clear "Other styles" toggle (or only shows the current set). Randomize picks only from the current body's sets (`both` included) and never produces a mixed look. Switching body re-applies defaults only for slots that were never touched (keep the existing rule in `wear` / body switching).
3. The server validates a saved look against the same rules where a choice is truly body-only (reject with 422 and a plain English message), so a hand-crafted request cannot equip girl-only items on the boy model if you mark them girl-only.
4. Accessories are enabled: `ACCESSORIES` lists real items (see contract), `AvatarLook.accessories` allows up to 4, each must exist and sit on its declared point, one per point.
5. Special outfits: a new **Special** collection with five presets in the "Outfits" category (names below). Each preset sets hair style + hair colour, garments and accessories in one tap. They appear only for their body set. Items are marked collection `special`, rarity `Legendary`.
6. Catalog order stays append-only (the comment "Frozen v3 catalog order … append only" and code-version indices must not break). Existing saved looks still load.
7. Tests updated/added for set filtering, random-by-body, accessory validation and presets; all suites pass.

## Contract with Claude's meshes (names are final; both GLBs contain every mesh)
| Preset (label) | Body set | Hair mesh (+ colour) | Garment meshes (slot) | Accessory meshes (point) |
|---|---|---|---|---|
| Blindfold Sorcerer | boy | `Hair_sorcerer` (white `#EDEBF2`) | `Outer_sorcerer` (outer, dark navy high-collar long coat), existing `Bottom_straight` black, `Shoes_boots` black | `Acc_blindfold` (face) |
| Curse King | boy | `Hair_curse_king` (pink `#E7A1B0`) | `Dress_curse_robe` (dress, white robe + black sash) | `Acc_curse_marks` (face) |
| Rookie Sorcerer | boy | `Hair_vessel` (pink `#E7A1B0`) | `Outer_vessel` (outer, short high-collar jacket with red hood), `Top_tee` black, `Bottom_straight` navy, `Shoes_sneakers` white | none |
| Black Swordsman | boy | `Hair_black_swordsman` (black) | `Outer_black_coat` (outer, long black coat), `Bottom_straight` black, `Shoes_boots` black | `Acc_black_sword` (back) |
| Lightning Knight | girl | `Hair_flash_knight` (chestnut `#7A4A2E`) | `Dress_white_knight` (dress, white + red knight dress), `Legs_tights` white, `Shoes_boots` white | `Acc_rapier` (waist) |

Material names you may tint (Claude will create exactly these): `SpecialCoat`, `SpecialTrim`, `SpecialRobe`, `SpecialSash`, `SpecialMetal`, `SpecialCloth`. Hair meshes use the existing `Hair` material. Garments of presets may offer one or two colourways; default colours as in the table.
Icons: `item_<id>` / `hair_<id>` PNGs will be rendered by Claude later; until then reuse an existing icon so the UI never shows a broken image.
Until Claude's GLBs land, the meshes are missing: the client must not crash when a mesh name is absent (skip it and log once in dev).

## Allowed files
- `backend/app/modules/club/**`, `backend/tests/` (avatar/club tests)
- `apps/client/src/avatar/**`, `apps/client/src/api/character.ts`, `apps/client/tests/avatar-*.test.mjs`
- `docs/API.md` / `docs/SCHEMA.md` (avatar sections only), `docs/handoffs/CODEX-AVATAR-BODY-SETS.md`

## Checks
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- A change needs a database migration or would invalidate saved looks.
- The "append only" catalog order cannot be kept.

## Handoff
Write `docs/handoffs/CODEX-AVATAR-BODY-SETS.md`: changes, actual test output, what was not verified, open questions for Claude (mesh/material needs).
