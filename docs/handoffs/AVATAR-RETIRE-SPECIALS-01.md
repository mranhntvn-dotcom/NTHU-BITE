# AVATAR-RETIRE-SPECIALS-01

## Done
- Backend: 3 presets removed (2 left). 7 entries (faces/hair sorcerer, curse_king, vessel; items sorcerer_coat, curse_robe, vessel_jacket; accessory blindfold) keep position and get `retired: True`; `retired: bool = False` added to the Face/Hair, CatalogItem and AccessoryItem models.
- Client: `offered()` in `studio/catalog.ts` hides retired entries but keeps the currently selected one; used in Studio face/hair/slot/accessory pickers; `randomLook` skips retired.
- `render_icons.mjs`: girl-set items render on the girl body. Retired icons are still rendered. 57 icons planned and written (the brief said 56). Accessory icons (blindfold, black_sword, rapier) are not generated; they use the fallback, as before.
- docs/API.md: one line on `retired`. Tests updated and added (backend + client).

## Checks
- backend pytest: 755 passed
- client typecheck: pass; lint: 0 errors, 27 warnings; npm test: 144 pass, 0 fail
- render_icons.mjs --plan: 57; real run: wrote 57 icons

## Not verified
- Studio UI on a device. Icons spot-checked in a montage: hair_flash_knight is small because the braid is long; coat/boots tiles crop the head by design (framed on the garment).
- Existing PNGs were all re-rendered (binary diffs).
