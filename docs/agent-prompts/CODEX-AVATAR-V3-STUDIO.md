# Codex task: avatar v3 Studio UI, icons and cleanup (client)

You are Codex. Task id `SHARED-AVATAR-V3-STUDIO`, leader/owner-approved 2026-11-10 (direct assignment,
no Issue number). Claude Code already moved the client renderer and API types to v3; another Codex run
owns the Python backend (`backend/**`): do not edit it.

## Read first
`AGENTS.md`, `apps/client/AGENTS.md`, `DESIGN_SYSTEM.md`, **`docs/features/SHARED-AVATAR-V3.md` (the
contract)**, `docs/handoffs/SHARED-AVATAR-STUDIO-UX.md` (your earlier Studio redesign), then the v3 code
Claude wrote: `apps/client/src/api/character.ts` (types, `DEFAULT_OUTFIT`, `normalizeAppearance`),
`apps/client/src/avatar/resolveLook.ts`, `AvatarFigure.tsx`. Do not change those three files or the
contract; if you need a change, list it in your report.

## Scope (edit only these)
- `apps/client/src/avatar/AvatarStudio.tsx`, `apps/client/src/avatar/studio/**`, `apps/client/src/avatar/PaperDoll.tsx`
  if it needs it, `apps/client/src/avatar/icons.generated.ts`, `apps/client/assets/avatar/icons/**`.
- Client tests: `apps/client/tests/avatar-studio-*.test.mjs` (update to v3), new tests as needed.
- New script `scripts/avatar/render_icons.mjs` (and `scripts/avatar/icons.json` if you want a spec file).
- Cleanup of the deleted v2 pipeline: `scripts/avatar_review/`, `scripts/check_character_asset.py`,
  `scripts/test_avatar_asset.py`, `scripts/test_avatar_review.py`, and `.gitattributes`' comment that
  names `scripts/avatar/generate_avatar.py`. Delete what only served v2; keep anything still used (grep
  first, and say what you removed).
- `docs/handoffs/SHARED-AVATAR-V3-STUDIO.md` (create).
- Three stale backend tests that still expect v2 (Codex 1 left them out of scope; see
  `docs/handoffs/SHARED-AVATAR-V3-BACKEND.md`): `backend/tests/test_avatar_v1.py`,
  `backend/tests/test_party_lobby.py`, `backend/tests/test_table_profile.py`. Update their **expectations**
  to the v3 contract (model id, migrated defaults, slot names); do not change `backend/app/**`. If a
  failure looks like a real backend bug rather than a stale expectation, stop and report it.

## Deliver
1. **Studio on the v3 catalog.** Categories: Body, Face & hair, then one per catalog slot in catalog order
   (`top, neck, outer, bottom, dress, legwear, shoes`), Accessories (empty state: "Accessories are coming
   soon."), Outfits. Body tab: body type picker (Boy / Girl) that swaps the figure; choosing a body type
   whose current look is the other type's untouched default applies that type's `body_types[].default`,
   otherwise keeps the user's choices. Face & hair: faces and hair styles grouped by `set` with the
   current body type's set first ("Boy styles" / "Girl styles" headings), eye colours (no eye style any
   more), hair colours, skin tones. Garment slots: item cards, colour swatches, and a "None" card for
   optional slots (`required: false`).
2. **Rules in `studio/catalog.ts`** (`wear`, `randomLook`): follow the contract (a dress clears top,
   bottom and neck; choosing a top or bottom clears the dress and fills the missing one; a tie needs a
   top from `requires.items`, so choosing the tie with another top switches the top to the first
   required item, and changing the top away from it clears the tie; shoes always set). No guessed ids:
   only ids from the catalog. `randomLook` keeps the current body type.
3. **Icons.** `scripts/avatar/render_icons.mjs` renders a square PNG icon (256 px, transparent or the
   current icon background style) for every catalog icon id (`face_*`, `hair_*`, `item_*` ids as the
   backend publishes them; read the ids from `GET /club/wardrobe` output or from
   `backend/app/modules/club/avatar_catalog.py`) using `design/avatar-v3/preview.html` the same way
   `scripts/avatar/render_preview.mjs` does (Playwright from `apps/client`). Faces/hair: head close-up;
   garments: the garment on the body with neutral colours, framed on the garment. Regenerate
   `icons.generated.ts` (keep its `linguist-generated` mark). Keep icons small (aim ≤ 40 KB each).
4. Keep the existing UX quality bar from `SHARED-AVATAR-STUDIO-UX` (touch targets, accessibility labels,
   English text only).
5. Run and report: `cd apps/client && npx tsc --noEmit -p . && npx eslint . && npm test`, and
   `cd backend && ../.venv/bin/python -m pytest` (if TestClient stalls in your sandbox, say so; Claude reruns it). Typecheck must
   pass with zero errors (the only current errors are in the Studio files you own). Do not hide failures.

## Report
Files changed/removed, commands + real results, open questions. Do not commit, push or merge.
