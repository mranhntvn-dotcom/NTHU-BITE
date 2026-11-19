# BRIEF-CROP-01 — Photo crop: drag and pinch on phones, Instagram/Facebook-style on desktop

**Owner:** shared client. Direct leader request 2026-11-19: "no zoom in / zoom out buttons; drag to move, pinch with fingers; on a computer crop like Facebook or Instagram". Base: `main` working tree with other uncommitted work; leave it alone. No commit/push/branch switch.

## Context
`apps/client/src/components/PhotoCropEditor.tsx` already has a `Gesture.Pan` + `Gesture.Pinch` (`:40-50`) and `− Zoom out / + Zoom in` buttons (`:99-100`). On the Android tablet, dragging and pinching did not work. The editor is shown inside `BiteSheet` (a React Native `Modal`, `src/components/ui.tsx:244`) via `CameraCapture.tsx:70` and `AvatarEditor.tsx:41`. On Android, gesture-handler gestures inside a `Modal` only work when the modal content has its own `GestureHandlerRootView` (the app root one at `app/_layout.tsx:50` does not reach into Modals). The sheet's `ScrollView` may also steal the pan.

## Goal and acceptance
1. **Phone/tablet:** one finger drags the photo, two fingers pinch-zoom (1×–4×, around the pinch focal point if feasible, otherwise the centre), the photo can never leave the frame (existing `bound`). The sheet does not scroll while a finger is on the crop frame.
2. **Desktop web (Instagram/Facebook style):** mouse drag moves the photo (cursor `grab`/`grabbing`); mouse wheel / trackpad pinch (`wheel` with `ctrlKey`) zooms; a **zoom slider** under the frame (drag a thumb, min 1×, max 4×) zooms too, on all platforms. A rule-of-thirds grid shows over the frame while dragging or zooming and fades out after.
3. Remove the `− Zoom out` / `+ Zoom in` buttons. Keep Rotate, Reset crop, Use this photo, Cancel crop, the circular avatar frame and the existing save maths (`:62-80`) — the saved crop must match what the frame shows at any zoom/offset.
4. Hint text becomes: "Drag to move. Pinch, scroll or use the slider to zoom."
5. Accessibility: the slider is `accessibilityRole="adjustable"` with label "Zoom", value text like "1.5 times", increment/decrement actions (±0.25); on web arrow keys adjust it.

## Allowed files
- `apps/client/src/components/PhotoCropEditor.tsx`
- `apps/client/tests/` (one small test if you extract a pure helper, e.g. clamping/zoom-around-point maths)
- `docs/handoffs/CROP-01.md` (new)

## Reuse
- `react-native-gesture-handler` (`GestureHandlerRootView`, `Gesture.Pan/Pinch/Simultaneous`), `react-native-reanimated` shared values already used in the file.
- Slider: follow the drag-surface pattern of `apps/client/src/avatar/studio/ColorPad.tsx` (`Surface`, PanResponder, web key handling, `touchAction: 'none'`), or a `Gesture.Pan` — no new dependency.
- Tokens/components: `colors`, `layout`, `BiteButton` from `src/components/ui.tsx`.

## Steps
1. Wrap the editor's gesture area in `GestureHandlerRootView` (harmless outside Modals).
2. Compose Pan + Pinch with `Gesture.Simultaneous`; keep bounds.
3. Add web wheel zoom (`onWheel` on web only, `preventDefault`), grab cursor, grid overlay.
4. Add the zoom slider; remove the two zoom buttons; update hint.
5. Checks; then on web (http://localhost:8081, a test account → Feed → new post → add photo, or Profile photo) verify drag, wheel and slider at 1100 px and 390 px and that the saved photo matches the frame. Screenshot to `.cache/crop/`. Native cannot be run: say so.

## Checks
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- Gestures still need a change in `ui.tsx` (`BiteSheet`) or the hosts to work (e.g. disabling the sheet ScrollView): report the exact change.
- The save maths would need changing to stay correct.

## Handoff
`docs/handoffs/CROP-01.md`

## Depends on
None.
