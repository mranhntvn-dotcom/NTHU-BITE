# CODEX-AVATAR-ICONS-ITEM-ONLY — Studio icons show the item itself in its best colour

**Owner:** Codex (ChatGPT). Leader request 2026-11-20. **Branch:** `feature/avatar-icons` (worktree given to you). Do not commit, push or merge.

## Problem
`scripts/avatar/render_icons.mjs` renders each `item_*` icon **on the body**.
- Legs, arms and torso fill most of the frame, and heads are cut off.
- Every item renders in a default grey.
- Framing differs from icon to icon. See `apps/client/assets/avatar/icons/item_hoodie.png`, `item_pleated_skirt.png`, `item_sneakers.png` and `item_cargo_pants.png`.

## Goal / Acceptance
- **Item only.** Hide the body, head, hair and every other garment mesh when rendering an `item_*` icon. Show only that item's meshes. Garments look as if worn by an invisible mannequin, keeping their worn shape.
- **Best colour per item.** For each item, pick the catalog colour that reads best at 64 px on the Studio's dark and light backgrounds.
  - Prefer a saturated, characterful colour. Avoid plain grey, black or white unless the item is defined by it (for example a white shirt or a black coat).
  - Use only colours that exist in that item's catalog `colors`.
  - Put the chosen ids in one table at the top of the script, `ICON_COLOR = { hoodie: '...', ... }`, and list them in the handoff for review.
- **Consistent framing.** Use the same camera angle for all items (slight 3/4, eye level) and fit the item bounding box with equal padding (~10%), centred. Shoes show as a pair, angled. Accessories and neckwear (tie) are framed tight on the object.
- Keep a soft, even light and transparent background, the 256 px PNG size, file names and the Metro import map the script already writes. Each PNG must stay under 40 KB (existing test `every published v3 icon has a registered 256px PNG within 40 KB`).
- `face_*` and `hair_*` icons are unchanged in behaviour (head framing). Re-render them only if the script requires a full run, and confirm they look the same.
- Regenerate all `item_*` icons.

## Allowed files
- `scripts/avatar/render_icons.mjs`
- `apps/client/assets/avatar/icons/item_*.png` (regenerated)
- the icon import map the script writes (keep its path and format)
- `docs/handoffs/AVATAR-ICONS-ITEM-ONLY.md` (new)

## Checks
- `node scripts/avatar/render_icons.mjs --plan` and then a full run (needs the repo `.venv` and `apps/client` Playwright; if the sandbox blocks Chromium, say so and stop).
- `cd apps/client && PATH=<repo>/.venv/bin:$PATH npm test` (icon size test included).
- Build a contact sheet PNG of all `item_*` icons (4×N grid) into the handoff folder or your scratch dir. Look at it yourself and fix anything cropped, empty or grey.

## Stop if
- An item's meshes cannot be isolated without changing GLBs or the catalog.
- The size limit cannot be met at 256 px.

## Handoff
`docs/handoffs/AVATAR-ICONS-ITEM-ONLY.md`: the colour table, the contact sheet path, checks actually run, and anything not verified.
