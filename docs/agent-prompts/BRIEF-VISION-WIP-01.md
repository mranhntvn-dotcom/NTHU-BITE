# BRIEF-VISION-WIP-01 — Dish recognition shows a "still under construction" rickroll; receipts keep working

**Task:** VISION (leader request 2026-11-21). Branch: new `feature/vision-wip` from `feature/demo-polish` (PR #4 is open from that branch; do not push). **Owner:** Sonnet implementer.

## Goal
BITE Vision **dish** recognition is not finished.
- When the user taps "Take a photo" or "Choose a photo" in **Dish** mode, the app does **not** open the camera/picker and does **not** call `/vision/recognize`. It shows a playful "still under construction" panel with a rickroll-style dancing animation.
- **Receipt** mode (the button on the right of the Dish/Receipt pair) works exactly as today.

## Acceptance
1. In `apps/client/src/components/MealFinder.tsx` `VisionPath` (around lines 132–232), Dish mode shows the panel instead of `pick()`. The panel contains:
   - the dancing animation (below);
   - the heading "Never gonna give you up… on this feature 🕺";
   - the body "Dish recognition is still under construction. Receipt scanning already works. Try it on the right!";
   - a primary button "Scan a receipt instead" → `switchMode('receipt')`;
   - a secondary "Pick from a canteen" → `onFallback`.
   It is dismissible by switching mode.
   - Update the Dish-mode helper text so it no longer promises recognition.
   - Make the Receipt button visually inviting while Dish mode is selected: a small "Works now" chip next to it.
2. **Animation (works on Android Expo Go, iOS and web; no new dependency):**
   - Generate an **original** 8–12 frame pixel-art sprite with Pillow: a little dancer in a beige trench coat with a quiff, doing the classic side-step and arm swing, on a transparent background, 160×160 per frame.
   - Write a script `scripts/vision_wip_sprite.py` (deterministic output) that saves frames to `apps/client/assets/vision/dance-0N.png`.
   - Animate in RN by swapping `require`d frames every ~110 ms with `setInterval`, paused when `AppState` is not active. Reduced motion shows frame 0 only.
   - Do **not** download or embed the real music video or any third-party GIF. The look is our own drawing that evokes the meme.
   - Also support an optional drop-in: if the team later adds `apps/client/assets/vision/rickroll.gif` themselves, document in the handoff the one line to switch to it. Do not add the file.
3. Accessible:
   - the animation has `accessibilityLabel="Animated dancer: this feature is still under construction"`;
   - the buttons are ≥44 pt;
   - all text is English.
4. Receipt flow untouched. `recognizeFood` stays in the API client for later.

## Allowed files
- `apps/client/src/components/MealFinder.tsx`
- `apps/client/src/components/UnderConstruction.tsx` (new)
- `apps/client/assets/vision/*` (generated frames)
- `scripts/vision_wip_sprite.py` (new)
- `apps/client/tests/*` only if an existing test asserts the old Dish behaviour
- `docs/handoffs/VISION-WIP-01.md` (new)

## Checks
- `.venv/bin/python scripts/vision_wip_sprite.py`, run twice: identical bytes.
- `cd apps/client && npx tsc --noEmit && npx eslint src/components/MealFinder.tsx src/components/UnderConstruction.tsx`
- `cd apps/client && PATH=../../.venv/bin:$PATH npm test`
- Do **not** start dev servers. A pitch app is running on :8000/:8081 for the leader. The lead does the visual check.

## Stop if
- MealFinder's Dish mode is reused elsewhere and the change would affect another screen.

## Handoff
`docs/handoffs/VISION-WIP-01.md`. Commit on `feature/vision-wip` with the repo's attribution line (`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`), but do not push.
