# CATALOG-DATA-2026-11 Handoff — real canteen menus, nutrition and photos

**Owner:** leader session (Claude Code), direct leader assignment (no GitHub Issue)
**AI agents used:** Claude Code (lead/integration), Codex (Shuimu menu transcription, dish crops),
Antigravity (nutrition estimates, signboard crops)
**Branch:** `sprint/2026-11-12`; no PR or push
**Date:** 2026-11-12
**Status:** Ready for Review

## Summary

- Merged `feature/better-search-engine` (smart acronym/typo search + 162 Xiao Chi Bu dishes).
  The smart-search fallback now reuses `dish_query`, so price/tag filters and sort still apply.
- Removed all seeded demo data from the leader's local DB (9 `demo_*` accounts and their rows,
  `[DEMO]` canteens/shops/dishes, 27 demo media files). Backup in `.local/backups/`.
- Real catalog now covers three canteens: Xiao Chi Bu 162, Shuimu 735 (12 stalls), Fengyun 167
  dishes. Every dish has kcal/protein/carb/fat (official where the source printed it, else estimate).
- 28 stalls registered as `food_shops` in `docs/data/nthu-venues.json` (shop picker).
- Client bundles 21 real dish photos (shown by `DishArt`) and 12 Shuimu storefront photos
  (dish detail sheet + shop picker). Every visible person was cropped out of storefront photos.

## Changed files

- `backend/app/modules/food/import_menu.py` (new): menu CSV -> catalog JSON; nutrition CSV upsert.
- `backend/app/modules/food/import_catalog.py`: an identical existing canteen row is reused.
- `backend/data/campus_food_catalog.json`: points at venue 1001 instead of a duplicate canteen 1.
- `backend/data/{fengyun,shuimu}_food_catalog.json` (new, generated).
- `backend/tests/test_import_menu.py` (new).
- `docs/data/nthu-venues.json`: 28 stalls; `docs/DATA.md`: import commands and ID ranges.
- `data-intake/` (new): SPEC, Shuimu `menu.csv` + images + NOTES/check, nutrition CSVs + NOTES/check.
- `scripts/catalog_photos.py` (new) -> `apps/client/assets/catalog/**`, `apps/client/src/catalogPhotos.ts`.
- `apps/client/src/components/{DishArt,DishCard,VenuePicker}.tsx`: show the bundled photos.

## API / schema impact

None. No migration, no API field. Photos are static client assets keyed by dish id / shop id;
moving them to the server would need a schema change and approval.

## Reproduce on another clone (from `backend/`, after migrating)

```
python -m app.modules.food.import_catalog data/campus_food_catalog.json --database data/bite.db
python -m app.modules.food.import_catalog data/shuimu_food_catalog.json --database data/bite.db
python -m app.modules.food.import_catalog data/fengyun_food_catalog.json --database data/bite.db
python -m app.modules.food.venues ../docs/data/nthu-venues.json
python -m app.modules.food.import_menu nutrition ../data-intake/nutrition/xiaochibu.csv
python -m app.modules.food.import_menu nutrition ../data-intake/shuimu/menu.csv --id-column id --id-offset 2000
python -m app.modules.food.import_menu nutrition <fengyun.csv rows that have a price> --id-column id --id-offset 3000
```

The Fengyun nutrition file has 286 rows but only 167 dishes have prices; filter it to priced ids first.

## Tests actually run

- Backend `pytest`: 604 passed, 1 failed — `test_anti_cheat_fourth_self_reported_meal_gives_no_xp`,
  which also fails on the sprint head before this work (pre-existing).
- `ruff check app/modules/food tests/test_import_menu.py`: clean.
- Client `npm run typecheck`: clean; `npm test`: 121 passed; `npm run lint`: 0 errors, no warnings
  in touched files.
- `data-intake/shuimu/check.py` and `data-intake/nutrition/check.py`: PASS.
- Manual (Playwright, web): Ginzeng search shows real dish photos; Four Seas dish sheet shows the
  storefront photo.

## Known problems / human follow-up

- 119 Fengyun rows have no price (all Parson Pasta, part of Moni Burritos, Zhen Yu Pin, others) and
  are not in the app.
- 203 Shuimu nutrition rows are low confidence; 25 聯豪 side dishes have no price; some 奕川香 names
  are taped over. See `data-intake/shuimu/NOTES.md`.
- No storefront photo exists for Ginzeng, 丘森, 聯豪 (menu-board photo used). Sign text 聯豪/朕豪 and
  利澤/利諍 should be checked on site.
- Nutrition estimates are labeled "CATALOG ESTIMATE" in the sheet; `interface.py` still calls
  `is_demo` nutrition "Demo catalog estimate".
- Source photos (`Shuimu Docs/`) and `Fengyun.csv` stay untracked; the Shuimu photos contain people.
