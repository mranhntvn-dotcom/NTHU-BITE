# SHARED-PROFILE-COMPACT — compact Profile at browser zoom

**Owner:** Social / shared avatar presentation  
**Agent:** Codex, no delegation or new dependency  
**Branch:** Existing `feature/accounts-together-reform`; direct task, no Issue ID  
**Date:** 2026-11-08  
**Status:** Ready for review

## Summary and scope

The screenshot shows browser zoom collapsing the previous hero into a tall stack.
Profile now keeps identity/bio/actual achievements in the left column and the
character on the right, including narrow CSS viewports. Character height responds
to both available width and viewport height. Identity/bio can wrap within their
column; compact bio text uses an ellipsis and full content remains in Edit profile.
Only server-returned earned badges are shown; empty accounts have an honest empty
state. Achievements remain hidden in the owner's shared-layout preview.

Currently wearing, the equipped-palette name and the Drag to rotate caption are
removed from the main hero. Wardrobe remains on the right and its preview, pose,
save, restore and cancel behavior is preserved. The extra display icon is removed
from the main hero; Profile options → Character display retains accessible
rotation, static fallback and model credits. Drag rotation still works.

The user wants a Roblox-like Wardrobe editor later. This is recorded as a future
direction, rather than claiming new garment assets/categories were implemented.

## Files and contracts

- Profile route: viewport-aware compact row, bio and actual achievement placement,
  display-options menu action and responsive character height.
- CharacterStage/Wardrobe: optional presentation sizing/control props, reduced
  main-hero chrome, retained loading/failure feedback and attribution in options.
- Table/Profile browser checks: actual saved bio/earned badge, preview privacy,
  menu-controlled rotation/static mode and zoom-equivalent viewport assertions.
- Feature spec, design system, documentation map and PR draft record this refinement.

No server/API/schema/auth/dependency change, data migration or original DB write.
Existing mixed work is preserved; no commit, push or merge is authorized here.

## Verification

Evidence: `.cache/profile-compact/`.

- TypeScript and ESLint pass without warnings; client unit tests: **63 passed**.
- Web and Android exports pass. A physical Android/iOS device was **not tested**.
- Table/Profile browser checks: **eight gates pass** in reduced and normal motion,
  with real disposable FastAPI/SQLite. Covers saved bio, an actually earned First
  chapter badge, preview privacy, zoom-equivalent row/height assertions, menu
  controls, wardrobe save/cancel/re-login and forced model-load failure.
- Live Metro/TCP check passes with the existing synthetic demo account. Hero
  heights are 392/340/283 CSS px at the 100/150/200% equivalent viewport sizes,
  and 268 px at 320 px width with its longer bio. No page errors.
- Mobile/zoom screenshots were inspected. An intermediate narrow layout used
  stale panel-width state during resize and cropped a raised arm. Sizing now
  derives directly from the current viewport and preserves a wider character
  aspect ratio. Final screenshots show the complete raised-arm pose at 320 px.
  Temporary renderer diagnostics were removed.
- Task whitespace check passes; original database hash matches the prior handoff.
- Backend tests and Python script suites were **not rerun**: no server, schema or
  Python source changed. Earlier suite counts are historical evidence.
- The Social scope check against origin/main correctly returns nonzero for the
  existing mixed/shared tree (4,695 paths at the check). No base/ownership policy
  change, exemption or cleanup was used to hide it.
Browser viewport checks simulate the CSS viewport sizes of 100/125/150/200%
zoom on a 1280×900 display, plus 390/320 px phones. They do not automate a
browser's chrome-level zoom control. Physical native-device acceptance is open.

## Python and integration

The existing whole-project inventory reports **16,018 / 26,569 nonblank lines =
60.29% Python**, and **724,597 / 1,881,863 source bytes = 38.50% Python**.
Evidence: `.cache/profile-compact/source-metrics.json`. The grading definition
remains unconfirmed; byte-based course compliance is not claimed. No padding,
duplicate Python or authored-source deletion was introduced. Running preview
and isolated schema-0015 data are retained from SHARED-TABLE-PROFILE.
