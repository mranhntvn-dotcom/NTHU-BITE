# SHARED-BRUTAL-UI Handoff — Brutal design system v2, phase 1

**Owner:** leader (direct request, no Issue number)
**AI agent used:** Claude Code
**Branch:** `feature/brutal-ui` (from `feature/accounts-together-reform` at `82db492`); not pushed
**Date:** 2026-11-12
**Status:** Ready for review. Merge **after** the base merge (spec section 5).

**Shared changes:** design tokens, shared UI primitives, tab bar, root layout, fonts. Leader-approved
in the conversation. One line in each of two owner files (see below).

## Summary

Phase 1 of [SHARED-BRUTAL-UI](../features/SHARED-BRUTAL-UI.md). Every screen picks up the new look
through the shared tokens and primitives, so no screen file needed a rewrite:
- Cream paper background, ink outlines and hard shadows.
- Unbounded and Space Grotesk fonts.
- Floating tab dock.
- Dish illustrations on Discover.
- One-time launch animation.

## Changed files

| Path | Change |
|---|---|
| `apps/client/src/components/tokens.ts` | Brutal palette; legacy keys keep their roles; new `palette`, `brutal` (outline, radius, `shadow()`, `slab()`), `motion` |
| `apps/client/src/components/ui.tsx` | Outlined slabs; buttons and icon buttons sink into their shadow on press; new `BiteChip` with a select spring; wordmark tile; sheet. Public APIs unchanged |
| `apps/client/src/components/BiteTabBar.tsx` | Floating dock; the active tab is a mint pill; desktop rail outline |
| `apps/client/app/_layout.tsx` | Loads Bite fonts; mounts `LaunchIntro` |
| `apps/client/src/motion/LaunchIntro.tsx` (new) | Bowl drop and bounce, letter pop, NTHU stamp, slide-up exit, ~1.8 s. Plays once per start, tap to skip; with reduced motion it shows a static frame for 300 ms |
| `apps/client/src/dishCategory.ts` (new) | Picks a category: catalog `Category:` field, then name keywords, then tags, then plate |
| `apps/client/src/components/DishArt.tsx` (new) | Category illustration on a tile; tile color rotates by dish id; accepts an optional real `photo` |
| `apps/client/src/components/DishCard.tsx` (Food) | Placeholder icon replaced by `DishArt`; card uses `brutal.slab` |
| `apps/client/src/components/FoodPassport.tsx` (Together) | `boxShadow: 'none'` on two borderless cards, which otherwise showed stray shadow edges |
| `apps/client/assets/fonts/` | Club fonts and OFL texts removed; Unbounded 700/800 and Space Grotesk 400/500/700 (static TTF from Google Fonts) with their OFL texts added |
| `apps/client/assets/dishes/*.png` (16, new) | Rendered illustrations |
| `scripts/dish_art/generate.py`, `render.mjs` (new) | Python SVG generator and Playwright PNG renderer; SVG sources in `design/dish-art/` |
| `scripts/test_dish_art.py`, `apps/client/tests/dish-category.test.mjs` (new) | Generator/client sync and category rules |
| `backend/app/modules/food/import_catalog.py` | Wrapped one line over 100 characters. It was failing Ruff and blocking `make test`; behavior is unchanged |
| `DESIGN_SYSTEM.md`, spec, `INDEX.md` | Pointer to the new system, phase 1 marked done |

No API, schema or migration change.

## Actual tests and results

- `make test`: passed, including scripts pytest (54 passed, 3 skipped), backend pytest, Ruff, node tests (103
  passed), typecheck, and ESLint (0 errors, 25 warnings, all present before this change).
- The category rules on the Food owner's real catalog (`origin/feature/better-search-engine`, 162 dishes)
  give rice 66, combo 17, toast 13, noodle 11, bao 11, drinks 9, burger 8, snack 7, omelet 6,
  sandwich 4, dumpling 3, wrap 3, soup 2, pancake 2, and **0 fallbacks**.
- Manual web check at 390×844, Chromium, Expo web, with a disposable database in the scratchpad that
  had that catalog imported:
  - Intro frames at 120, 450, 800, 1150 and 1500 ms; the login screen; all five tabs; Discover cards.
  - No page errors.
  - Evidence: `.cache/brutal-ui/sheet-intro.png`, `sheet-tabs.png`, `sheet-discover2.png`, `dish-sheet.png`.
- Not run: native iOS/Android (hard shadows on Android must be checked on a device), e2e suites.

## Known problems and follow-up

- 66 dishes are rice, so Discover repeats the rice art. Tile colors rotate to soften this. A curry or
  cutlet variant, or the real BITE Vision photos in phase 3, will fix it properly.
- Dish names from the catalog still carry vendor prefixes such as `[Haofu Curry]` (Food owner data).
- Screen-specific heroes (Discover, Planner, Table, Profile) only got the new tokens. The phase 3 owner
  tasks in the spec cover the per-screen polish (bento Profile, sticker Passport and so on).
- Metro on the NTFS data drive did not pick up file changes during the run; restart with `--clear`.
- Merge conflicts are expected in `tokens.ts`, `ui.tsx`, `BiteTabBar.tsx`, `_layout.tsx` and
  `DishCard.tsx` against `origin/feature/SOCIAL-feed-enhancements`. When merging, keep this branch's
  versions and re-apply that branch's functional additions. Exclude its committed `.cache/` folder.

## Security and privacy

No network use at runtime: fonts and art are bundled. Illustrations are original; fonts are OFL.
The preview database and account were disposable, kept in the scratchpad.
