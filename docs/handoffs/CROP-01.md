# CROP-01 handoff

Changed: `apps/client/src/components/PhotoCropEditor.tsx` only. Save maths untouched.
- Editor wrapped in `GestureHandlerRootView` (fixes gestures inside the `BiteSheet` Modal on Android, untested).
- Pan + Pinch (pinch zooms around the focal point, 1x-4x, bounds kept); rule-of-thirds grid fades in on touch and out after 0.5 s.
- Web: wheel / ctrl+wheel zoom around the cursor, grab/grabbing cursor, `touchAction: none`.
- Zoom slider (Pan gesture) under the frame; role adjustable, label "Zoom", value "N times", increment/decrement actions, arrow keys on web.
- Removed Zoom in / Zoom out buttons; new hint text.

Checks (apps/client): typecheck pass; lint 0 errors (27 existing warnings, none in this file); npm test 142 pass, 0 fail.
Not run: browser check at 1100/390 px, screenshots in `.cache/crop/`, any native device. No unit test added (maths stays inline worklets).
Risk: the sheet ScrollView may still steal the pan on native; if so `BiteSheet` in `ui.tsx` needs a change (not made).
