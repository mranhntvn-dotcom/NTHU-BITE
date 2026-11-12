# Campus Food Data Intake — Shared Spec (2026-11-12)

Staging area for real canteen data before it is imported into the app. Nothing here touches
the database, schema, API or client. Two agents work in parallel, each in its own folder only.

| Agent | Writes ONLY in | Job |
|---|---|---|
| Codex | `data-intake/shuimu/` | Read the 36 Shuimu menu photos, build the Shuimu menu CSV (with nutrition), crop shop and dish images |
| Antigravity | `data-intake/nutrition/` | Estimate calories and macros for every Xiao Chi Bu and Fengyun dish |

## Read-only inputs (never edit, move, rename or delete)

- `Shuimu Docs/*.jpg` — 36 photos of Shuimu (水木) stall menus, 1280x960.
- `Fengyun.csv` — 286 Fengyun (風雲樓) dishes; some rows already have calories/macros.
- `backend/data/campus_food_catalog.json` — 162 Xiao Chi Bu (小吃部) dishes; key = `dishes[].id`.

## Common rules

- UTF-8 CSV with header, comma separated, quote fields that contain commas. English text for
  notes; keep Chinese names exactly as printed (proper names / menu text are not translated away).
- Never invent dishes, prices or shops. If a photo is unreadable, list it in the NOTES file instead.
- Prices are whole TWD. When a menu shows a temporary promo price next to a regular price, use the
  regular price and put the promo in `notes`.
- `category` must be one of: rice, noodles, soup, dumplings, bao, sandwich, burger, toast, pasta,
  curry, congee, salad, snack, dessert, drink, combo, addon, other.
- Diet: `is_vegetarian` = TRUE only when the menu says 素 / vegetarian / vegan or the item has no meat,
  fish or seafood by its name (e.g. plain toast with jam). Otherwise FALSE.

## Nutrition estimation rules (both agents)

- Units: `kcal` integer 1–5000; `protein_g`, `carb_g`, `fat_g` grams with one decimal, all >= 0.
- Internal consistency: 4·protein + 4·carb + 9·fat must be within ±12% of kcal.
- Assume a typical Taiwanese campus single portion (rice bowl ≈ 250 g cooked rice; noodle bowl ≈
  200 g cooked noodles; drink = 500 cc unless the menu says otherwise; sugar = full sugar unless stated).
  Combos/sets = sum of their parts. Add-ons (加料) = the add-on alone.
- `basis`: `official` if the source already gives that value (Fengyun rows with calories filled),
  else `estimate`. Keep official values unchanged and estimate only the missing fields.
- `confidence`: high (standard dish, clear portion), medium, low (vague name, unknown portion).
- `method`: short English note, e.g. "250g rice + 120g fried chicken cutlet + veg".
- These are estimates, not lab values; the app will label them as estimates.

## Output files

### Codex — `data-intake/shuimu/`

`menu.csv` — one row per orderable item/variant (single vs set = two rows, set has is_combo TRUE):

```
id,store_name,store_name_english,location,location_english,dish_name,price,calories,protein,carbs,fat,is_vegetarian,is_official,cuisine,is_combo,category,EnglishName,ChineseName,source_photo,shop_image,dish_image,nutrition_confidence,notes
```

- First 18 columns are identical to `Fengyun.csv` (location = 水木餐廳, location_english = Shuimu).
  `dish_name` = "<Chinese> <English>" like Fengyun. `EnglishName`: printed English if any, else a
  faithful translation. `is_official` = FALSE (nutrition is estimated). ids start at 1.
- `source_photo` = file name of the photo the row was read from.
- `shop_image` = relative path of the shop crop, e.g. `images/shops/ginzeng.jpg`.
- `dish_image` = relative path of the dish crop, or empty when the menu has no photo of that dish.

Images:
- `images/shops/<shop-slug>.jpg` — one crop per shop of its signboard/logo (best available photo).
- `images/dishes/<shop-slug>/<id>-<dish-slug>.jpg` — only where the menu shows a real photo of that
  specific dish; tight crop around the food, no upscaling, JPEG quality 90, skip if smaller than 120 px.
- Slugs: lowercase ASCII, hyphens.

`NOTES.md` — shops found (Chinese + English name, photos used), unreadable items, assumptions,
duplicates across photos, and anything a human must check.

### Antigravity — `data-intake/nutrition/`

`xiaochibu.csv` (162 rows, every dish in the catalog JSON):

```
dish_id,name,price_twd,kcal,protein_g,carb_g,fat_g,basis,confidence,method
```

`fengyun.csv` (286 rows, every row of Fengyun.csv):

```
id,store_name_english,EnglishName,price,kcal,protein_g,carb_g,fat_g,basis,confidence,method
```

`NOTES.md` — assumptions per vendor, rows with low confidence, any input problems found
(duplicate ids, impossible official values, etc.). Report input problems; do not fix input files.

## Done = checks pass

Each agent writes a small check script inside its own folder (`check.py`) that verifies: row count,
unique ids, required columns, value ranges, the ±12% macro consistency rule, and (Codex) that every
image path in the CSV exists. Run it and paste the result at the end of NOTES.md.
