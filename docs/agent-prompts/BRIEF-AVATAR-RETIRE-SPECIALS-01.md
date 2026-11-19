# BRIEF-AVATAR-RETIRE-SPECIALS-01 — Hide three unfinished Special characters; correct Studio item previews

**Owner:** shared Avatar. Direct leader request 2026-11-19: "for now keep only Black Swordsman and Lightning Knight and remove the unfinished characters", and "the item previews in Customize do not show correctly".
**Base:** branch `feature/avatar-hair-outfit-redo` (main tree), with the Black Swordsman update merged. Do not commit, push or switch branches.

## Part A — hide three Specials (they stay decodable)
The characters to hide are **Blindfold Sorcerer, Curse King and Rookie Sorcerer**. Their exclusive catalog entries are:

| Kind | IDs |
|---|---|
| Faces | `sorcerer`, `curse_king`, `vessel` |
| Hair styles | `sorcerer`, `curse_king`, `vessel` |
| Items | `sorcerer_coat`, `curse_robe`, `vessel_jacket` |
| Accessory | `blindfold` |

Look up the exact IDs in `backend/app/modules/club/avatar_catalog.py`.

1. Remove the three presets from `PRESETS` (`avatar_catalog.py:732`). Keep `black_swordsman` and `lightning_knight`.
2. Keep every face, hair, item and accessory entry in the served catalog, in the same position, so outfit-code indices and saved looks keep working. Mark each one with `'retired': True`. Add an optional `retired: bool = False` field to the matching Pydantic models so the API schema validates.
3. Client (`apps/client/src/avatar/**`, `apps/client/src/api/character.ts`): Studio pickers, Randomize and preset lists must **not offer** retired entries. A look that already uses one still loads and renders, and the current selection stays visible in its picker as the selected tile, so the user can switch away.
4. Backend: saving or decoding a look that contains a retired entry stays valid. No 422 is needed: these items worked before and may be in saved slots.
5. Do not touch the GLB meshes.
6. Update the tests:
   - Presets: exactly 2 presets, IDs `black_swordsman` and `lightning_knight`.
   - Retired entries are not offered by the Studio catalog helpers.
   - An old look and an old outfit code using `curse_king` still load.
   - Update `docs/API.md`, avatar section, with one line about `retired`.

## Part B — Studio item previews
`apps/client/src/avatar/icons.generated.ts` has 39 icons, but the catalog asks for 56. The 17 Special faces, hair and items have no PNG, so Studio shows a fallback. Also, `scripts/avatar/render_icons.mjs:69` always renders garments on the **boy** body, so girl-only items such as `white_knight_dress`, `knight_socks` and `knight_boots` render wrong.

1. In `render_icons.mjs`, render items whose `set` is `girl` on the girl body, the same way faces and hair already do at lines 61 and 65.
2. Skip retired entries in the generator, or render them; either is fine. Run `node scripts/avatar/render_icons.mjs`, which regenerates every PNG and `icons.generated.ts` from the current GLBs. Chromium works on this machine.
3. Spot-check the generated PNGs for Black Swordsman: the hair, face, coat and the new `swordsman_boots`, if present. Spot-check Lightning Knight: hair, face, dress, socks and boots. Also check a few base items: tee, hoodie, cargo and sneakers. Each one is centred, not cropped, and shows the right garment.

## Allowed files
- `backend/app/modules/club/avatar_catalog.py`
- `backend/app/modules/club/outfits.py` and `wardrobe.py`, only if validation needs it
- `backend/tests/` (avatar tests)
- `apps/client/src/api/character.ts`
- `apps/client/src/avatar/**`
- `apps/client/tests/avatar-*.test.mjs`
- `scripts/avatar/render_icons.mjs`
- `apps/client/assets/avatar/icons/*`
- `docs/API.md`
- `docs/handoffs/AVATAR-RETIRE-SPECIALS-01.md`

## Checks
- `cd backend && ../.venv/bin/python -m pytest -q`
- `cd apps/client && npm run typecheck && npm run lint && npm test`
- `node scripts/avatar/render_icons.mjs`, then confirm the icon count matches the plan (`--plan`).

## Stop if
- Hiding entries would change outfit-code indices.
- The client cannot render a look whose entry is hidden from the pickers.

## Handoff
`docs/handoffs/AVATAR-RETIRE-SPECIALS-01.md`

## Depends on
The Black Swordsman Codex update merged into this branch.
