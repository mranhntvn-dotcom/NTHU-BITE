# BRIEF-COLOR-PICKER-01 — Drag-to-pick colour palette in Avatar Studio

**Owner:** Shared Avatar (client only). Direct leader request 2026-11-19: "open a colour palette and drag the hue and shade", not type hex.
**Base:** `main` at `0cc16f4` or later. No commit, push or merge.

## Goal
Opening **Custom** under any colour in Avatar Studio (hair, eyes, clothing tints, Special colours) shows a real colour picker:
1. A **saturation/brightness square**: x = saturation 0→100, y = brightness 100 (top) → 0 (bottom), background = the current hue at full strength. A round thumb sits at the current colour; tapping or dragging anywhere in the square moves it.
2. A **hue bar** under it: a horizontal rainbow (0→360°); tapping or dragging moves a thumb and changes the hue, keeping saturation/brightness.
3. Every move updates the preview square and the hex field live. The hex field stays as a secondary input: typing a valid hex moves both thumbs.
4. Presets, recent colours, Base/Accent tabs, "Use automatic accent" and **Apply custom color** keep working exactly as now. Nothing is saved until Apply.

## Acceptance
- Works on web (mouse drag and touch) and native; dragging inside the picker does not scroll the Studio page.
- Grey colours (saturation 0) keep the last hue the user chose, so dragging the square out of grey does not jump to red.
- Accessibility: both controls have `accessibilityRole="adjustable"`, a label ("<label> saturation and brightness", "<label> hue"), an `accessibilityValue` text (e.g. "saturation 60%, brightness 80%", "hue 210°"), and `accessibilityActions` increment/decrement (square: brightness ±5; hue: ±10°). On web, arrow keys on the focused control do the same (square: Left/Right = saturation ±5, Up/Down = brightness ±5). Focus ring uses `colors.link` like the existing controls.
- Disabled state (`disabled` prop) blocks all interaction and dims the controls.
- The old Hue and Lightness `ColorStrip` rows are removed.
- Layout fits 360 px wide: square full width of the panel (max 420), about 160 px tall; hue bar 28 px tall; thumbs at least 24 px; touch targets at least 44 px tall.

## Allowed files
- `apps/client/src/avatar/hexColor.ts` (add HSV helpers)
- `apps/client/src/avatar/studio/ColorPad.tsx` (new)
- `apps/client/src/avatar/studio/CustomColors.tsx`
- `apps/client/tests/avatar-hex-colors.test.mjs`
- `docs/handoffs/COLOR-PICKER.md` (new)

## Reuse
- `apps/client/src/avatar/hexColor.ts:1` `parseHex`, `channel`, `rgbHex` (module-private, reuse inside the file), `hexToHsl`/`hslToHex` pattern.
- `apps/client/src/avatar/studio/CustomColors.tsx:83` `Picker`: keep its state model (`tone`, `setCurrent`, `editingAccent`); replace only the two `ColorStrip` blocks (lines ~144-154) and the HSL plumbing they need. Delete `ColorStrip`, `HUES`, `LIGHTNESS` if unused afterwards.
- `apps/client/src/avatar/CharacterStage.tsx:39` existing `PanResponder` usage (no new gesture library).
- `expo-linear-gradient` (already a dependency, `apps/client/package.json:33`) for the square (white→hue horizontally, transparent→black vertically as an overlay) and the hue bar (stops at 0/60/120/180/240/300/360°).
- `apps/client/src/components/tokens.ts` `colors`; `apps/client/src/components/ui.tsx` `isFocusVisible`, `layout`.

## Contract
`hexColor.ts` adds:
```ts
export type Hsv = { hue: number; saturation: number; value: number }; // 0-360, 0-100, 0-100
export function hexToHsv(hex: string): Hsv;
export function hsvToHex(hsv: Hsv): string; // uppercase #RRGGBB, clamps inputs
```
`ColorPad.tsx` exports:
```ts
export function ColorPad(props: {
  label: string; hsv: Hsv; disabled: boolean; onChange: (next: Hsv) => void;
}): JSX.Element; // renders the square + hue bar
```
`Picker` keeps an `Hsv` (with the last non-grey hue remembered) instead of `Hsl` for the current colour, converts with `hsvToHex` for the hex field and preview.

## Steps
1. Add `Hsv`, `hexToHsv`, `hsvToHex` to `hexColor.ts`. Keep `hexToHsl`/`hslToHex` only if still used anywhere (`grep -rn hexToHsl apps/client`); otherwise remove them and their test.
2. Add tests in `avatar-hex-colors.test.mjs`: round-trip `#3366CC`, `#000000`, `#FFFFFF`, `#808080`; `hsvToHex({hue:0,saturation:100,value:100}) === '#FF0000'`; `hue:120` → `#00FF00`; `value:0` → `#000000`; out-of-range inputs clamp (e.g. saturation 140 → same as 100, hue 360 → same as 0).
3. Build `ColorPad.tsx`: measure each control with `onLayout` (width/height); `PanResponder` with `onStartShouldSetPanResponder: () => !disabled`, `onMoveShouldSetPanResponder: () => !disabled`, `onPanResponderTerminationRequest: () => false`; compute position from `evt.nativeEvent.locationX/locationY` on grant and from the grant position + `gestureState.dx/dy` on move (locationX is unreliable once the pointer is over the thumb), clamped to the box. Thumbs use `pointerEvents="none"`.
4. Add accessibility props and web arrow-key handling (`onKeyDown` on web only, same pattern as other web-only props in `CustomColors.tsx:62`).
5. In `CustomColors.tsx` `Picker`, render `<ColorPad>` where the strips were; typing a valid hex updates the HSV (keep the previous hue if the typed colour is grey).
6. Run the checks, then open the app (`scripts/dev.sh` is already running at http://localhost:8081; log in, Profile → Customize → Hair → Custom) and verify drag with a mouse at 1100 px and 390 px widths. Save a screenshot under `.cache/color-picker/`.

## Checks
- `cd apps/client && npm run typecheck && npm run lint && npm test`
- Manual web check from step 6 (say if you could not run it).

## Stop if
- `expo-linear-gradient` does not render on web or native in this setup: stop and report; do not add a dependency.
- Making the picker work needs a change outside Allowed files (e.g. the Studio ScrollView must disable scrolling): report the exact change needed.

## Handoff
`docs/handoffs/COLOR-PICKER.md`: what changed, real check output, screenshots, what was not verified (native devices).

## Depends on
None.
