# COLOR-PICKER handoff

## Changed
- `hexColor.ts`: added `Hsv`, `hexToHsv`, `hsvToHex`; removed unused `hexToHsl`/`hslToHex`.
- `studio/ColorPad.tsx` (new): saturation/brightness square + hue bar (expo-linear-gradient, PanResponder, adjustable a11y, web arrow keys, disabled dimming).
- `studio/CustomColors.tsx`: Picker state uses `Hsv`; greys keep the last hue; removed `ColorStrip`, `HUES`, `LIGHTNESS`.
- `tests/avatar-hex-colors.test.mjs`: HSV round-trip/clamp test replaces the HSL test.

## Checks (apps/client)
- `npm run typecheck`: pass.
- `npm run lint`: 0 errors, 27 warnings; 2 new `react-hooks` warnings in ColorPad.tsx (refs written during render, lines 24 and 27).
- `npm test`: 141 pass, 0 fail.

## Not verified
- Lead check (2026-11-19, Chromium, scratch DB): at 1100 px and 390 px, dragging the square and the hue bar updated the hex live (e.g. #8B16D9 → #164DD9 → #336DFF); at 390 px the Studio did not scroll while dragging; Right arrow on the focused hue bar stepped the hue. Screenshots: `.cache/color-picker/desktop-1100.png`, `phone-390.png`.
- Native devices not tested; page-scroll blocking relies on `touchAction: none` (web) and non-terminable responder (native).
- Hue bar is 44 px tall (brief said 28 px visual, 44 px target); no separate visual/target split.
