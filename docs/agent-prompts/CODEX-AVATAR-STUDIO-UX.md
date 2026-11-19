# Codex task: Avatar Studio interaction redesign (client only)

You are Codex. Claude Code is the lead on this avatar refresh and is rebuilding the avatar model,
wardrobe and backend catalog in parallel. **You own the avatar customization UI only.**
The leader approved the avatar refresh on 2026-11-10 (High impact, approved plan). No Issue number:
use the task id `SHARED-AVATAR-STUDIO-UX`.

## Read first
`AGENTS.md`, `apps/client/AGENTS.md`, `DESIGN_SYSTEM.md`, `docs/features/SHARED-AVATAR-V2.md`,
`docs/API.md` (wardrobe section), then `apps/client/src/avatar/AvatarStudio.tsx`,
`apps/client/src/avatar/CharacterStage.tsx`, `apps/client/app/(tabs)/profile.tsx` (how the studio opens)
and the shared UI components it uses (`BiteSheet`, `BiteButton`, `ClubTabs`, ...).

## Problem (from the product owner)
Customizing the avatar feels clumsy and sometimes buggy. Example: **Save is at the very bottom of a
long scrolling sheet**, so you must scroll down after every change to save. The owner wants it to feel
refined and polished, like a modern mobile game's dressing room.

## Goals
1. **Fixed layout:** the 3D preview stays visible at the top; category tabs sit under it; only the
   option area scrolls. A **sticky action bar** (Save, Cancel, Undo) is always reachable without
   scrolling. Save shows clear busy/success/error states and is disabled when nothing changed.
2. **Guard unsaved changes:** closing with unsaved changes asks "Discard changes?" (keep/discard).
3. **Compact option grids:** item cards in an evenly sized grid (3–4 columns on phones, more on
   wide web), with the selected state obvious. Colors for the selected item appear directly under
   the grid, without a separate scroll.
4. **Category tabs** scroll horizontally if they overflow, remember the last tab while the sheet is
   open, and move the camera framing as today (`framingFor`).
5. **Fewer taps:** tapping a worn accessory or outerwear removes it (already partly true; keep it
   consistent); Random look stays a floating button on the preview; pose chips sit on the preview.
6. **Reliability:** fix any race or stale-state bugs you find (double-save, the draft being reset
   while the sheet is open, the revision going stale after outfit saves, etc.). Describe each fix.
7. **Accessibility:** keep labels, `accessibilityState`, focus order and 44 px touch targets; respect
   reduced motion for any new animation.

## Hard constraints
- **The wardrobe is being replaced.** Never hardcode item, hair, eye, face or slot ids, counts or
  labels. Everything must come from the catalog (`useWardrobeCatalog`) exactly as the code does now.
  Empty categories must render gracefully (an empty state, no crash).
- **Allowed paths:** `apps/client/src/avatar/AvatarStudio.tsx`, new files under
  `apps/client/src/avatar/studio/**`, client tests in `apps/client/tests/avatar-studio*.test.mjs`,
  `apps/client/e2e/avatars.mjs` (only to follow the new layout), and your handoff
  `docs/handoffs/SHARED-AVATAR-STUDIO-UX.md`.
- **Do not edit:** `apps/client/src/avatar/look.ts`, `AvatarFigure.tsx`, `AvatarCanvas.tsx`,
  `icons.generated.ts`, `apps/client/assets/avatar/**`, `apps/client/src/api/**`, `scripts/**`,
  `backend/**`, design tokens, navigation, or `package.json` (no new dependencies). Claude Code is
  changing the model, catalog and `look.ts` at the same time. If you need a contract change, write it
  in your handoff instead of making it.
- English for all UI text. No commit, stash, reset, checkout, branch switch or push. Do not delete or
  reformat other people's files. This workspace has many unrelated uncommitted changes: leave them alone.

## Checks to run and report (say exactly what was not run)
```
cd apps/client && npm run typecheck && npm run lint && npm test
```
If a web build is feasible, also run `node e2e/avatars.mjs` (see the file for prerequisites) and
report the result honestly.

## Handoff
Write `docs/handoffs/SHARED-AVATAR-STUDIO-UX.md` from `templates/` (or the existing handoff format):
what changed, files touched, bugs fixed, checks run with results, what is not done, and any contract
requests for Claude Code.
