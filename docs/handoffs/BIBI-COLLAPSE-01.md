# BIBI-COLLAPSE-01 handoff

Files: `apps/client/src/components/BibiSearch.tsx`.

- `collapsed` state, reset in `search()`. Hide button (IconButton chevron-up, "Hide Bibi's answer") at the panel's top-right, hidden while `useTutorial().target === 'bibi-dish'`.
- Collapsed: one row (question, "N dishes", chevron-down, label "Show Bibi's answer"); the full panel is hidden with `display: none`, not unmounted, so nothing refetches and `Reveal` does not scroll.
- Checks: `npm run typecheck` shows no BibiSearch errors; the only errors are in PhotoCropEditor.tsx (another implementer's file). `npm run lint` 0 errors, no BibiSearch warnings. `npm test` 142/142 pass.
- Not run: web screenshots at 1100/390 px (`.cache/bibi-collapse/`), no browser or test account here.
- Risk: the `expanded` state on the hide button is on a wrapping View, because `IconButton` takes no state prop. Editing `ui.tsx` was not allowed.
