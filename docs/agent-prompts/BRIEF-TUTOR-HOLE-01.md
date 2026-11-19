# BRIEF-TUTOR-HOLE-01 — Tutorial spotlight matches its rounded gold ring

**Owner:** shared client (tutorial). Direct leader report 2026-11-19 (tablet): the lit area around the highlighted control is a sharp rectangle while the gold ring is rounded. Base: `main` working tree with other uncommitted work; leave it alone. No commit/push/branch switch.

## Goal and acceptance
- The undimmed spotlight is a rounded rectangle whose corners match the inner edge of the gold ring (radius 14 at `h`, see `src/tutorial/TutorialProvider.tsx:186-191`). No undimmed corner wedges outside the ring, on web and native, Day and Night themes, in tabs and in sheets (`inSheet` uses `SHEET_DIM`).
- Touch behaviour unchanged: taps outside the spotlight are still blocked; taps inside reach the control.
- The pulse ring (`ringMotion`) and card placement are unchanged.

## Allowed files
- `apps/client/src/tutorial/TutorialProvider.tsx`
- `docs/handoffs/TUTOR-HOLE-01.md` (new)

## Reuse / approach
Current dim = four rectangles around `h` (`TutorialProvider.tsx:181-185`). Keep those four views for touch blocking but make them transparent, and draw the dim with ONE `pointerEvents="none"` view using the big-border trick: position it at `h.x - B, h.y - B`, size `(h.right - h.x) + 2B` × `(h.bottom - h.y) + 2B`, `borderWidth: B`, `borderColor: dim colour`, `borderRadius: 14 + B`, where `B` is larger than the screen (e.g. `Math.max(bounds.width, bounds.height) + 100`). Its inner edge is then a rounded rect of radius 14 exactly on the hole. Check it renders on web (react-native-web supports large borders) and that nothing else in the overlay is clipped. If the trick misbehaves on web, use the same idea only for the four corners (r×r views) and stop to report.

## Steps
1. Implement as above; keep `fullDim` handling as is.
2. Run checks; on web (http://localhost:8081, sign in with a test account, Settings → Replay tutorial) take a screenshot of one step and confirm the corners. Native cannot be run: say so.

## Checks
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- The overlay needs changes outside the allowed file.

## Handoff
`docs/handoffs/TUTOR-HOLE-01.md`

## Depends on
None.
