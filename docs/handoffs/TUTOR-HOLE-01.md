# TUTOR-HOLE-01

Changed `apps/client/src/tutorial/TutorialProvider.tsx`: the four touch-blocking views are now transparent; the dim is one `pointerEvents="none"` view with a huge border (B = max(bounds)+100, radius 14+B) inside an overflow-hidden full-overlay wrapper, so the hole is a rounded rect of radius 14 matching the ring. `fullDim` unchanged.

Checks: typecheck pass; lint 0 errors (27 pre-existing warnings); npm test 142/142 pass.
Not run: web screenshot, native, Day/Night, sheet visual check.
