# VISION-WIP-01 handoff

Dish mode in `MealFinder` VisionPath now shows `UnderConstruction` (dancing pixel-art sprite, heading, body, "Scan a receipt instead", "Pick from a canteen") instead of opening the camera/picker or calling `/vision/recognize`. Receipt mode is unchanged. Dish helper text no longer promises recognition; a "Works now" chip sits next to the Receipt button in Dish mode. `recognizeFood` stays in the API client.

Files: `apps/client/src/components/MealFinder.tsx`, `apps/client/src/components/UnderConstruction.tsx`, `scripts/vision_wip_sprite.py`, `apps/client/assets/vision/dance-01..10.png`, this file, the brief.

Animation: 10 frames swapped every 110 ms; paused when AppState is not active; reduced motion shows frame 0.

Optional GIF: add `apps/client/assets/vision/rickroll.gif` yourself, then in `UnderConstruction.tsx` replace `<Dancer />` with `<Image source={require('../../assets/vision/rickroll.gif')} style={{ width: 160, height: 160 }} accessibilityLabel={LABEL} />` (also in a comment in the file). Not added.

Checks: sprite script run twice, identical md5 (pass); `tsc --noEmit` and eslint on both components (pass); `npm test` 155/155 (pass).
Not run: any visual check or device/web run (lead does it); no dev servers touched. Sprite frames were eyeballed on a contact sheet only.
Open: MealFinder is used by MealJournal and VenuePicker, but only VisionPath changed, so Dish mode there shows the panel too (intended).
- Lead follow-up (2026-11-21): the team's `rickroll.gif` (220×220, 23 frames, 264 KB, supplied by the leader) is now the animation; reduced motion shows the still sprite frame `dance-01.png`. Seen on web at 1280×800; not yet seen on Android Expo Go (animated GIF support there is untested).
