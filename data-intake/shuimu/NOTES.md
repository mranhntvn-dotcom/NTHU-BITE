# Shuimu menu intake — 2026-11-12

Lane-local handoff for the direct Codex assignment; no GitHub Issue number was provided.
Binding contract: `../SPEC.md`; writes are confined to this folder.

## Result and use

- **36/36 source photos visually inspected**, including overlapping menus and unlabeled food posters. Small text was enlarged with PIL into `work/`; original photos were never edited.
- **735 CSV rows, 12 shops and 13 dish crops** produced for this task.
- `menu.csv` is UTF-8 with the exact 24-column SPEC header. IDs are consecutive from 1. All nutrition is estimated (`is_official=FALSE`).
- Every row includes `basis=estimate; method: ...` in `notes`, because the fixed CSV header has no separate basis/method columns.
- `work/photos.json` maps all 36 sources to their review roles and SHA-256 hashes. `work/crops.json` records exact original-pixel crop boxes, output dimensions and linked row IDs. `work/crop-review.jpg` previews the retained crops.
- `work/build.py` contains the manual transcription and can rebuild the CSV/crops; it reads only source JPGs and writes only in this lane. Run `python3 data-intake/shuimu/check.py` from the repository root after any edits.
- **Lead update:** Antigravity owns shop signboard crops. All 735 `shop_image` fields are empty for the lead to fill. Existing files under `images/shops/` are preserved; Codex no longer generates or includes them in its crop manifest or preview.

## Shops and counts

English shop names without a printed English brand are transliterations/descriptive names, not claims of an official English trading name. Chinese menu names remain as photographed; parenthetical size, portion and selection qualifiers distinguish variants.

| Shop as photographed | English name used | Rows | Source photo numbers |
|---|---|---:|---|
| Sandwich Express早午餐 | Sandwich Express | 195 | 1, 7, 10, 32 |
| 利澤和食 | Li Ze Japanese Cuisine | 69 | 8, 15 |
| 韓棧鍋物 | Han Zhan Hot Pot | 78 | 2, 20, 30 |
| 奕川香 | Yi Chuan Xiang | 49 | 9, 12, 27 |
| 翔羚 | Xiang Ling | 35 | 14, 16, 26 |
| 蓉城吳抄手 | Rong Cheng Wu Wontons | 22 | 18 |
| 聯豪 | Lian Hao | 30 | 3, 4, 5, 11, 13, 17, 29 |
| Ginzeng | Ginzeng | 22 | 19, 23, 25 |
| 丘森 | Cho Sen | 52 | 28, 36 |
| 飯冰冰手作甜品 | Fan Bing Bing Handmade Desserts | 64 | 34 |
| A華加湯滷味 | A Hua Soup-Braised Food | 74 | 6, 31, 33, 35 |
| 四海遊龍 | Four Seas Dragon | 45 | 21, 22, 24 |

## Prices, variants and duplicates

- Prices are whole TWD. No covered or illegible price was guessed.
- **Human-approved exception representation:** the seven 四海遊龍 products printed at **TWD 7.5 per piece** are represented as **two pieces for TWD 15**. Their names and row notes state the two-piece quantity and printed unit price; nutrition is for two pieces. The TWD 7, 8 and 11 products remain one-piece rows. This does not assert a shop minimum order quantity. Menu photographs show plates with multiple pieces, not the CSV's unit portion.
- A華 大陸妹 has a second-portion TWD 10 offer; the regular TWD 20 is retained and the offer is recorded in its row notes.
- Ginzeng's sixteen fried rice/noodle rows use the crossed-out **regular** prices, with the November promotional prices in notes. No duplicated promo rows were created.
- Sandwich Express has its three named signature singles and their posted black-tea sets. A/B sets are also expanded for breakfast mains using the printed **+35 / +45** upgrade prices. A adds one hash brown and black tea; B adds four nuggets and black tea. The source photo for these expanded sets is the upgrade board; notes name the base-price source. Separately priced upgrade rows are retained as orderable modifiers and explicitly exclude a main. Do not add an upgrade twice to an already complete set.
- Bread substitutions and other toppings are modifier rows with their printed surcharge and the replacement/add-on food alone. They are not independently priced full meals. Drink substitutions say pay the difference but have no fixed standalone surcharge; use the listed drink prices, rather than inventing a modifier price.
- 韓棧 hotpots expand the two uncovered proteins (pork/chicken), three stated starches, and single/set variants. The explicitly marked vegetarian kelp-tofu option is also expanded. Covered beef wording was not restored. Set hotpots add a small side; other Korean sets add side plus soup. Confirm that a single hotpot includes its selected starch. Cold noodles are marked summer only.
- 利澤 ramen expands the four printed broth choices (pork bone, soy sauce, miso, spicy) at the same posted dish price. Rice-to-noodle and cheese upgrades are separate modifiers. The starred rice dishes advertise free cheese for NTHU students/staff with ID; ordinary cheese surcharge is retained.
- Ginzeng BOX A/B/C are configurable products. They remain one row per posted box/set product; changing daily side dishes and arbitrary combinations of components are described in notes, rather than invented as separately named/priced dishes. BOX A has one starch choice + two sides, B two starches + two sides, C two starches + four sides. Combo +39 includes prawn crackers and a chosen drink. Nutrition uses a representative chicken/vegetable box and sweet drink; Coke Zero or sugar-free lime water would change it.
- Slash-separated choices with legible names are expanded for 奕川香 rice/noodles, 四海遊龍 noodles/glass noodles, and 翔羚 explicitly named set alternatives. 翔羚 set 3 lists pork-ball soup only; no unprinted fish-ball-soup variant was invented.
- Cho Sen M/L variants are separate only where both prices are printed. Single-price signature drink sizes follow column alignment and need verification. Ice/sugar adjustments without a price difference remain choices; nutrition defaults to full sugar. Explicit sweet/unsweetened soy milk and breakfast black tea are separately represented.
- Overviews are deduplicated against their close-ups. See the per-photo ledger below; no photo is silently skipped.

## Omitted or unresolved menu text

These omissions are deliberate. They require a clearer menu or vendor confirmation before rows can be added.

1. **奕川香, photo 12 (`507128f5682fe871b13e24.jpg`):** one fried-rice name is taped out (TWD 80 visible); two rice names are taped out (TWD 125 and 110 visible). Surviving English fragments do not establish the exact covered Chinese names or availability. No rows were invented.
2. **韓棧, photo 30 (`c8985a301aea9ab4c3fb3.jpg`):** 辣炒年糕 is labeled winter-only. Tape covers enough of the single/set prices that they cannot be reliably read; neither price is entered. The separately taped protein choice on photo 2 and bibimbap alternative on photo 30 are not reconstructed.
3. **蓉城吳抄手, photo 18 (`7e1559b7196d9933c07c1.jpg`):** the last noodle line ends in 鍋麵 and clearly costs TWD 110, but its first character is uncertain after enlargement. It is excluded rather than assigned a guessed name. The preceding 打滷麵 at TWD 90 is included.
4. **聯豪, photo 29 (`c848b8def804785a21157.jpg`):** 25 side dishes have per-100g nutrition captions but **no prices**: 洋蔥炒蛋, 紅蘿蔔炒蛋, 蒸蛋, 炒四季豆, 清炒花椰菜, 炒地瓜葉, 炒大白菜, 炒大陸妹, 炒大黃瓜, 炒海茸, 炒瓠瓜, 炒空心菜, 炒絲瓜, 炒苦瓜, 炒茄子, 炒菠菜, 炒豆芽, 炒高麗菜, 炒青紅椒, 炸豆腐, 紅燒冬粉, 紅燒豆乾丁, 紅燒豆腐, 蠔油杏鮑菇, 麻婆豆腐. Do not infer their prices from neighboring main dishes.
5. **聯豪, photos 3/4/5/11/13 and plate thumbnails in 17/29:** full plates have no dish labels or full-plate price. They cannot safely be mapped to a specific priced main-only row. They are not added as invented rice meals.
6. **丘森, photos 28/36:** 保冷袋 / Isothermic Bag (TWD 30) is non-food and is excluded. The price remains documented here; no fake calories are assigned.
7. Very small ordering-machine/secondary counter boards in wide photos 15/33 cannot reliably establish additional items beyond the readable primary boards. The A華 noodle list is recovered from the clearer photo 35.

## Translation and naming review

The SPEC asks for printed English where available, even when the board translation is wrong. The CSV preserves those translations and flags conflicts in row notes. A human should approve display translations before import:

- Sandwich Express: 薯餅蛋 burger is printed as “Ham Burger”; 麥香雞 as “Sausage Burger”; 火腿蛋 as “Chicken Leg Burger”; 起司蛋 as “Tuna Burger”. Chinese ingredients control the diet/nutrition estimate.
- Its 手作雞排吐司 says “Handmade Pork Chop Toast”; 起司蛋 toast says “Bacon Egg”; 薯餅 egg pancake says “Radish Cake”; 義式肉醬麵 says “Satay Beef Noodles”; 香蒜 toast says “Pestos”.
- 聯豪 烤圓鱈 is printed as “Fried Fish Fillet” despite its Chinese grilled-fish name. A華 has several loose translations such as 鱈魚板 / “Processed squid fishcakes” and 冬粉 / “Guannmian noodles”. They are preserved, not silently rewritten.
- Store sign lettering and all transliterations should be checked by the canteen owner before official publication. No external source was used to substitute a different shop identity.

## Nutrition assumptions and human verification

- Values are **estimates, not measurements**. Rice meals assume about 250g cooked rice, noodle bowls about 200g cooked noodles, and drinks **500ml unless a volume is printed**. Breakfast explicitly prints 500cc. Cho Sen uses M/L letters without volumes, so **both use the SPEC 500ml default** until cup volumes are confirmed; price variants are still distinct.
- Macros are estimated from the described ingredients/portion templates, then calories use rounded `4*protein + 4*carbs + 9*fat`. Passing consistency verifies arithmetic, not accuracy against a measured portion. One-decimal macros may introduce a small rounding difference.
- No numerical nutrition database or lab values were consulted. Photo boards at 聯豪, 利澤, 奕川香 and A華 do print calories, sometimes explicitly per 100g and sometimes without a usable portion basis. They were **not imported as official Shuimu nutrition**; every row remains `is_official=FALSE` per the binding output rule. The original photos remain the record of those printed figures.
- Combos sum modeled parts. Ginzeng configurable bundles, Korean hotpot ingredients/side dishes, signature nut/milk drinks, and buffet/滷味 quantities need physical portion checks. The ordinary 100g buffet chicken estimate is increased for explicitly large legs; pork belly and bacon have separate higher-fat estimates.
- A華 prices generally buy one small piece, one basket, one noodle portion, or the stated meat portion. They **do not** buy 100g merely because the menu has a calorie figure. Quail egg, Prince noodles and glass noodles have portion-specific estimates. Ask the vendor for actual piece/basket weights, broth oil and dipping sauce.
- Add-ons represent only their food: cheese slice, ham/bacon, egg/hash brown, noodle portion, dessert scoop or tea topping. No base meal is included. Dessert topping scoops are assumed 30–50g, with specific smaller peanut/condensed-milk portions. Full shaved-ice/dessert portions vary substantially.
- TRUE vegetarian flags follow explicit vegetarian options or meat-free named ingredients. Standard pork/seafood dumplings are not assumed vegetarian merely because their Chinese name highlights cabbage/chives. Unspecified meat sauces, wontons, stocks and configurable boxes remain FALSE. Ask about stock, lard, gelatin and fish ingredients before using flags for allergy/religious decisions. Vegetarian here includes eggs/dairy and does not mean vegan.
- **Human verification priorities:** unresolved/covered names and prices above; Cho Sen M/L volumes and signature size alignment; Korean single-pot starch inclusion and vegetarian substitutions; A/B eligibility and serving contents; Ginzeng actual chosen sides/drink; portion weights for every low-confidence row; printed English conflicts.

### Low-confidence nutrition rows

There are **203 low-confidence rows**. This is nutrition confidence, separate from the unreadable-item omissions above. The following exact IDs make review actionable:

| Shop | Count | Row IDs |
|---|---:|---|
| Sandwich Express | 1 | 82 |
| Li Ze Japanese Cuisine | 1 | 154 |
| Han Zhan Hot Pot | 78 | 155–226, 620–625 |
| Yi Chuan Xiang | 11 | 248–258 |
| Rong Cheng Wu Wontons | 1 | 321 |
| Ginzeng | 6 | 379–384 |
| Cho Sen | 10 | 424–428, 432–436 |
| Fan Bing Bing Handmade Desserts | 21 | 480–500 |
| A Hua Soup-Braised Food | 74 | 501–574 |

## Image decisions

- All 13 deliverable dish crops use **original source pixels**, JPEG quality 90, no upscaling and no source EXIF. Source filenames and exact coordinates are in `work/crops.json`.
- Every retained dish crop is at least **160px in both dimensions**, tightly framed around the food. No people are included in the deliverable crops.
- The 13 dish images are: Sandwich Express handmade beef burger; 韓棧 bibimbap; 四海遊龍 signature potstickers, cabbage dumplings, beef-broth dry noodles, large pork wontons, corn soup, Sichuan pepper noodles and mushroom chicken-leg soup; 翔羚 beef noodles + vegetables, pork rice + vegetables + pork-ball soup, wonton soup + dry noodles and wonton soup + pork rice.
- The 四海遊龍 mushroom soup board photograph visibly contains noodles despite being labeled as soup. It is attached only to the printed soup product and should be visually checked by the owner; it is not reused for an invented noodle variant.
- Ginzeng's labeled rice/noodle food photographs are too short after tight cropping. Padding a food crop with menu labels to reach 160px would violate the requirement, so none are delivered. Similar undersized breakfast, Korean and 翔羚 rice thumbnails are skipped. The best 奕川香 sesame-chicken bowl crop also falls below the threshold after removing the caption.
- Configurable BOX component photos, mixed dessert examples and unlabeled 聯豪 plates cannot be mapped uniquely to a complete priced item, so they remain unlinked. Text-only 蓉城 and A華 menus have no suitable dish photos.
- A menu photograph documents appearance, not the weight or item count used for a nutrition estimate. Unit-price dumpling photographs contain several pieces; their row notes explicitly distinguish the photo from the 1/2-piece CSV serving.

## All-photo review ledger

Numbers refer to the sorted source filenames, not new names for source files. Close-ups in `work/` were disposable inspection aids only; no source was renamed.

| No. | Source filename | Visual review / duplicate handling |
|---:|---|---|
| 1 | `00c2e046a09c20c2798d34.jpg` | Overview; duplicate of close-up panels 7, 10, 32; shop sign visible |
| 2 | `01c6ce6d8eb70ee957a64.jpg` | Five hotpots; protein/starch alternatives, single/set prices |
| 3 | `023293acd37653280a6712.jpg` | Unlabeled full plate; no price, not a separate orderable item |
| 4 | `0bd12f446f9eefc0b68f9.jpg` | Duplicate unlabeled full plate; no plate price |
| 5 | `117b66e4263ea660ff2f10.jpg` | Unlabeled vegetarian-looking plate; no name or price |
| 6 | `1e9e310d71d7f189a8c613.jpg` | Green/red basket hotpot items and vegetables |
| 7 | `21420dd84d02cd5c941333.jpg` | Signature products, burgers, croissant upgrade |
| 8 | `3c1ce782a75827067e4921.jpg` | Donburi, ramen broth choices, dry noodles and sides |
| 9 | `4a4829d4690ee950b01f23.jpg` | Dish photo panel; prices come from photo 12; small ambiguous/shared protein images not linked |
| 10 | `4c4f57c91713974dce0236.jpg` | Egg pancakes, drinks, add-ons and set upgrades |
| 11 | `4e975d021dd89d86c4c98.jpg` | Duplicate unlabeled purple-rice plate; no price |
| 12 | `507128f5682fe871b13e24.jpg` | Full priced menu; three covered names omitted |
| 13 | `56bb6b282bf2abacf2e311.jpg` | Duplicate of purple-rice plate in photo 11 |
| 14 | `6d05689f2845a81bf15432.jpg` | Twelve priced rice dishes; food-only thumbnails under 160px high |
| 15 | `6d88f015b0cf309169de20.jpg` | Wide duplicate of photo 8; ordering screen too small for additional transcription |
| 16 | `7057b3d3f30973572a1830.jpg` | Six set boards plus noodle and soup lists; alternatives expanded |
| 17 | `7ccc61592183a1ddf8926.jpg` | Priced chicken, pork, fish mains; small shop heading visible |
| 18 | `7e1559b7196d9933c07c1.jpg` | Text menu; last noodle name partly unclear, price 110 visible |
| 19 | `7e9a7e003edabe84e7cb31.jpg` | BOX A/B/C, +39 combo, choices; component images not standalone priced products |
| 20 | `7f154a830a598a07d3482.jpg` | Overview duplicate of photos 2 and 30 |
| 21 | `837ff2ecb23632686b2717.jpg` | Overview duplicate of photos 22/24; shop sign visible |
| 22 | `8aa0163256e8d6b68ff918.jpg` | Noodles, dumpling soups, soups, drinks and matching photos |
| 23 | `8b3c6aa62a7caa22f36d27.jpg` | Eight fried-rice dishes; regular and November promo prices; tight food-only images under 160px high |
| 24 | `a5d96b412b9babc5f28a19.jpg` | Dumplings, noodles, chicken soups, noodle/glass-noodle choices |
| 25 | `a63d18bb5861d83f817028.jpg` | Eight fried-noodle dishes; regular and November promo prices; tight food-only images under 160px high |
| 26 | `bc7eaae6ea3c6a62332d29.jpg` | Overview duplicate of photos 14/16; shop sign visible |
| 27 | `c13543a7037d8323da6c22.jpg` | Overview duplicate of photos 9/12; shop sign visible |
| 28 | `c240a0c4e01e6040390f25.jpg` | Drink menu duplicate of photo 36; best complete shop logo |
| 29 | `c848b8def804785a21157.jpg` | Twenty-five side dishes with nutrition but no prices; no invented rows |
| 30 | `c8985a301aea9ab4c3fb3.jpg` | Bibimbap, dumplings, rolls, noodles and sets; rice cake prices covered |
| 31 | `cdf2ed62adb82de674a916.jpg` | Tofu, braised items, mushrooms, meat portion prices |
| 32 | `d2a0712731fdb1a3e8ec35.jpg` | Toast, grilled sandwiches, noodles, snacks and bread upgrades |
| 33 | `dbbfcc238cf90ca755e814.jpg` | Overview duplicate; + noodle section also legible in photo 35; shop sign visible |
| 34 | `dfbc732c33f6b3a8eae75.jpg` | Full dessert and topping menu, shop sign; generic dessert images not mapped |
| 35 | `e6461ad75a0dda53831c15.jpg` | Counter board duplicate plus eleven noodle add-ons |
| 36 | `f42818b25868d836817926.jpg` | Best readable drink and topping menu; non-food bag excluded |

## Handoff / prepared PR text

**Summary:** Stage the photographed Shuimu menus as a 735-row, bilingual, estimated-nutrition CSV, with 13 source-proven dish crops and an offline validator. Shop image fields are intentionally empty under the lead update; Antigravity handles signboards. Covered names/prices and unpriced buffet sides remain documented omissions. No API, database, application, source-photo or nutrition-lane changes are part of this task.

**Validation:** `python3 data-intake/shuimu/check.py` checks the exact header, reviewed per-shop row counts, IDs, duplicate variants, whole-TWD prices, numeric ranges, boolean/category values, macro consistency, source filenames, referenced image paths, JPEG quality, crop dimensions/pixels and all 36 source hashes. Eight negative self-checks make sure malformed data is rejected.

**Scope gate:** `python3 scripts/check_scope.py --owner food --base origin/main` ran and **failed** (exit 1), reporting 4,696 changed paths across the existing workspace versus that remote base, including shared paths. No scope exemption, base change or policy edit was made. This data task has explicit authorization only for `data-intake/shuimu/`; the broad gate result is not a claim that this task edited those other files.

**Concurrent workspace activity:** the final Git status also showed new backend/catalog/docs edits outside this lane. They were left untouched; this task did not create or revert them.

**Not run:** app/backend tests, TypeScript/lint/build, import or DB checks, external nutrition verification and in-person vendor checks. No new dependencies, Git commit/push/checkout/stash, DB changes, or files outside the assigned lane were written by this task. This NOTES file serves as the handoff because the explicit lane restriction prohibits writing `docs/handoffs/`.

## Validator result

Command: `python3 data-intake/shuimu/check.py`

```text
PASS: 735 rows; 12 shops; 24 columns in exact SPEC order.
PASS: unique consecutive ids; no duplicate variants; whole-TWD prices; ranges, flags and categories.
PASS: all nutrition estimated; one-decimal macros; every row within +/-12% of Atwater energy.
PASS: 13 dish crops; all paths exist and all crops are source-matched JPEG quality 90 without resizing or EXIF.
PASS: 735 empty shop_image fields; shop signboards are handled by Antigravity/the lead.
PASS: every dish crop >=160px on both axes; crop bounds and row mappings verified.
PASS: 36/36 source photos reviewed in manifest; source SHA-256 hashes unchanged.
PASS: 8 negative validator self-checks rejected invalid data.
REVIEW: 203 low-confidence nutrition rows; see NOTES.md for omitted/unclear menu text.
```

Exit code: 0.
