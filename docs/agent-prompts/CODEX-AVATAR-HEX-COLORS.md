# CODEX-AVATAR-HEX-COLORS — Pick any colour with a hex code

**Owner:** Codex (gpt-6.2-sol, high). Direct leader assignment 2026-11-19, no GitHub Issue.
**Base:** branch `feature/ui-avatar-special` (body sets, accessories and Special presets already landed: see `docs/handoffs/CODEX-AVATAR-BODY-SETS.md`, which you wrote).
**Tree:** only the worktree you were started in. Do not commit, push or merge.

## Goal (leader's words)
"Colours for clothes are too restrictive. Upgrade to choosing colours with a hex-code palette."

## Facts (verify)
- `Equipped.color`, `Hair.color`, `Eyes.color` are swatch ids (`backend/app/modules/club/avatar_catalog.py:83-90`), validated against each item's `colors` list (e.g. `:128`, `:423`). Swatches can carry an `accent`.
- Some colourways are progression rewards (`PROGRESSION_COLORS`, rarity Rare/Epic/Legendary/Seasonal) and are unlocked through the progression module.
- Outfit codes encode swatch indices (v7 39 chars, v8 44 chars) in `backend/app/modules/club/outfits.py`; the client mirrors parts of this in `apps/client/src/avatar/**`.
- Rendering tints materials per mesh in `apps/client/src/avatar/AvatarFigure.tsx` / `resolveLook.ts`.

## Acceptance
1. Every clothing item, every accessory, hair and eyes accept **either** a catalog swatch id **or** a custom colour `#RRGGBB` (uppercase or lowercase, exactly 7 chars). Skin stays swatch-only.
2. Clothing with an accent: a custom colour may set `accent` too (optional `accent: "#RRGGBB"`); when omitted, the renderer derives a readable accent (e.g. 25% darker, or the item's default accent) — pick one rule and document it.
3. Reward colourways stay rewards: named Rare/Epic/Legendary/Seasonal swatches still need their unlock. A custom hex is always allowed, but it never grants a reward's name/badge.
4. Server validation: reject malformed hex with 422 and a plain English message; never trust client hex for anything but tinting. Existing swatch looks and v7/v8 outfit codes still load; add a new code version that can carry custom colours (keep checksum + canonical re-encode checks; length limit stays reasonable, document it).
5. Avatar Studio colour UI, for each slot that has colours: the existing swatch row **plus** a "Custom" control that opens a small picker:
   - a hex text field with live validation and a preview chip,
   - a grid of ~24 preset colours (reuse design tokens where sensible),
   - a hue strip and a lightness strip built with existing RN primitives (`Pressable`/`View`, no new dependency),
   - "Recent colours" (last 6, per device, best effort; never required to work).
   Works at 390 px and 1280 px, keyboard and screen-reader labels in English.
6. Randomize keeps using catalog swatches (no random hex).
7. Tests: backend (hex accepted/rejected per slot, reward swatches still gated, old codes decode, new code round-trips), client unit tests for hex parsing, accent derivation and code encoding.

## Allowed files
- `backend/app/modules/club/**`, `backend/tests/` (avatar/club/outfit tests)
- `apps/client/src/avatar/**`, `apps/client/src/api/character.ts`, `apps/client/tests/avatar-*.test.mjs`
- `docs/API.md`, `docs/SCHEMA.md` (avatar sections), `docs/handoffs/CODEX-AVATAR-HEX-COLORS.md`

## Not yours (Claude is working there now)
`scripts/avatar/**` and the GLB assets. Do not edit them.

## Checks
- `cd backend && ../.venv/bin/python -m pytest -q` (if the sandbox blocks the Starlette test client, use the same local shim you used last time and say so)
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- A database migration is needed, or existing looks/codes cannot keep loading.

## Handoff
`docs/handoffs/CODEX-AVATAR-HEX-COLORS.md` with changes, real test output, unverified items.
