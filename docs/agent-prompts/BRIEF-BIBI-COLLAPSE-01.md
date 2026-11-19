# BRIEF-BIBI-COLLAPSE-01 — Collapse Bibi's answer after asking

**Owner:** food (Discover / Bibi client). Direct leader request 2026-11-19: "add a minimise button for Bibi after asking". Base: `main` working tree with other uncommitted work; leave it alone (other implementers are editing `src/tutorial/TutorialProvider.tsx` and `src/components/PhotoCropEditor.tsx`). No commit/push/branch switch.

## Goal and acceptance
- Once Bibi has an answer, error or is thinking (the conversation panel at `src/components/BibiSearch.tsx:176`), a small **Hide answer** button sits at the panel's top-right corner. It is an `IconButton` with a chevron-up icon and the label "Hide Bibi's answer".
- Pressing it collapses the panel into one compact row. The row shows the asked question (one line, truncated), the number of results ("5 dishes"), and a **Show answer** control (chevron-down, label "Show Bibi's answer"). Pressing the row or that control expands the panel again with the same result. Nothing is re-fetched.
- Asking a new question, or tapping a suggestion chip, always expands the panel.
- The search field and chips stay visible in both states. The page does not jump when collapsing: the existing `Reveal` must not scroll when the panel collapses or expands.
- Tutorial: the `bibi-dish` target (`:195`) must still be reachable. While the tutorial step is waiting on `bibi-dish`, do not allow collapse: hide the button when `useTutorial().target === 'bibi-dish'`.
- Accessibility: `accessibilityState={{ expanded }}` on both controls. Touch targets are at least 44 px.

## Allowed files
- `apps/client/src/components/BibiSearch.tsx`
- `docs/handoffs/BIBI-COLLAPSE-01.md` (new)

## Reuse
- `IconButton`, `Reveal` from `src/components/ui.tsx`; `BiteIcon` names follow Ionicons (`chevron-up`, `chevron-down`).
- `useTutorial` from `src/tutorial/TutorialProvider` (already used in this file for `complete`).
- Existing styles: `bubble()`, `typography`, `colors`, `brutal`.

## Steps
1. Add `collapsed` state. Reset it to `false` inside `search()` before the request.
2. Render the collapse button and the collapsed row as described.
3. Run the checks. On web (http://localhost:8081, a test account), ask Bibi "noodles under 100", collapse, expand and ask again at 1100 px and 390 px. Save screenshots to `.cache/bibi-collapse/`.

## Checks
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- The change needs edits outside the allowed file.

## Handoff
`docs/handoffs/BIBI-COLLAPSE-01.md`

## Depends on
None.
