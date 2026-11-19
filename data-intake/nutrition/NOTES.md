# Campus Food Nutrition Estimation — Notes & Methodology

**Lane:** Antigravity  
**Date:** 2026-11-12  
**Target Datasets:**
- `data-intake/nutrition/xiaochibu.csv` (162 rows, 100% complete)
- `data-intake/nutrition/fengyun.csv` (286 rows, 100% complete)

---

## 1. Executive Summary

Nutrition estimates and macro analyses were generated for all dishes across **Xiao Chi Bu (小吃部)** and **Fengyun Building (風雲樓)** in strict compliance with `data-intake/SPEC.md`:
1. **Preservation of Official Data:** For all 137 rows in `Fengyun.csv` with official calories (`basis = official`), official values were preserved verbatim. For the 16 You Ji Fast Food rows that had official calories but empty macronutrient fields, macros were estimated to align with official kcal within <1% discrepancy.
2. **Estimation Methodology:** For all 162 Xiao Chi Bu dishes and 149 estimated Fengyun dishes (`basis = estimate`), calories and macros (`protein_g`, `carb_g`, `fat_g`) were modeled using standard Taiwanese campus food portion benchmarks (Taiwan FDA / HPA food composition references).
3. **Internal Consistency:** All estimated dishes strictly satisfy the spec consistency equation:
   $$\left|\frac{4 \times \text{protein} + 4 \times \text{carb} + 9 \times \text{fat} - \text{kcal}}{\text{kcal}}\right| \le 12\%$$
   The overwhelming majority of generated estimates achieve $< 2\%$ internal variance.

---

## 2. Vendor Assumptions & Portion Modeling

### A. Xiao Chi Bu (162 Dishes)

Standard portion baseline: White rice bowl ≈ 250 g cooked white rice (~70 g carbs, 6 g protein, 1 g fat = ~315 kcal); noodle bowl ≈ 200 g cooked noodles (~60 g carbs, 8 g protein, 1.5 g fat = ~285 kcal); standard beverage cup = 500 cc full sugar.

1. **Haofu Aged Black Curry – Taiwanese-Style Rice Bowl (IDs 1–14, 14 dishes)**
   - **Base:** 250 g cooked rice + 150 g rich black curry sauce with simmered onions, carrots, and potatoes (~96 g carbs, 10 g protein, 12 g fat base = 540 kcal).
   - **Protein Additions:**
     - Simmered beef / pork (80 g): +18–22 g protein, +7–8 g fat (+120–140 kcal).
     - Fried fish fillet / chicken cutlet / pork katsu (90–120 g): breaded panko coating adds ~10–12 g carbs and 10–16 g fat (+170–270 kcal).
     - Surf & Turf combo (ID 9): dual protein portions (60 g fish + 80 g chicken) yielding 890 kcal, 38 g protein.
   - **Rice Bowls (IDs 10–14):** 250 g rice + 80–100 g stir-fried meat with seasonal vegetables; Kung Pao includes roasted peanuts; Seared Beef Belly accounts for marbled beef fat content.

2. **Ichi-Ban Fast Food (IDs 15–31, 17 dishes)**
   - **Base Bento Structure:** 250 g cooked rice + 3 Taiwanese bento side dishes (braised greens, tofu/corn, seasonal vegetables cooked with light oil, providing ~10 g carbs, 4 g protein, 6 g fat).
   - **Meats:**
     - Whole bone-in chicken legs (IDs 16, 28): 180–200 g leg meat (35–40 g protein, 18–25 g fat); fried variant has flour batter coating absorbing oil.
     - BBQ Pork / Taiwanese sausage (IDs 15, 17–20): honey-glazed char siu and traditional sweet sausages (~25–30 g fat).
     - Fried pork chop / katsu / chicken cutlet (IDs 21–27): 110–130 g portions with crispy breading.
     - Ice Pad Thai with Chicken Thigh (ID 29): 200 g chilled noodles with sesame-peanut dressing and sliced chicken thigh.
     - Vegetable Bento (ID 31): 250 g rice + 4 vegetable sides + braised firm tofu (480 kcal, 14 g protein).

3. **Korea Singapore Indonesia International Cuisine / Han Cheng (IDs 32–66, 35 dishes)**
   - **Herbal / Turmeric Chicken Legs (IDs 32–34, 37, 40):** Steamed and braised chicken legs in medicinal herbal, turmeric, or honey glazes; lower oil absorption compared to deep-frying.
   - **Thai & Southeast Asian Specialties (IDs 35–36, 41–42, 47, 52–59, 61–62):**
     - Red Curry & Rendang (coconut milk simmered sauces add ~10–12 g saturated fat).
     - Thai Basil Minced Pork (ID 52): Pad kra pao minced pork with fried egg (730 kcal, 30 g protein, 31 g fat).
     - Rendang Beef (ID 61): slow-braised lean beef shank (730 kcal, 34 g protein).
   - **Fried Rice Bowls (IDs 60, 63–65):** 300 g Indonesian Nasi Goreng fried with eggs and aromatics (620 kcal base); cheese topping adds 40 g melted cheese (+100 kcal, 6 g protein, 8.5 g fat); fish fillet combo adds breaded white fish.
   - **Bibimbap (ID 45):** 250 g rice, seasoned spinach, bean sprouts, kimchi, sliced pork, gochujang, topped with fried egg (740 kcal, 32 g protein).

4. **Beef Noodle Soup / Su Beef Noodles (IDs 67–81, 15 dishes)**
   - **Noodle Bowl Baseline:** 200 g cooked noodles (60 g carbs, 8 g protein) in rich beef bone broth (~10 g fat, 4 g protein).
   - **Meat Portions:** 80 g braised beef shank (IDs 67, 72, 76) providing ~22 g protein; tendon additions contribute gelatinous collagen protein (low fat); three-treasures bowls (shank, tendon, tripe) provide up to 44 g protein.
   - **Dumpling Soups (IDs 71, 75, 79):** 10 standard pork and cabbage dumplings (~45 g each, 18 g protein, 45 g carbs, 22 g fat) served in beef broth.
   - **Broth Only / Plain Soups (IDs 70, 80, 81):** Broth without noodles/meat = 120 kcal; beef soup with 100 g shank without noodles = 320 kcal.

5. **Bao so hard (IDs 82–98, 17 dishes)**
   - **Savory Steamed Bao (IDs 82–86):** 110 g bao bun with seasoned ground pork or chicken/cheese fillings (270–280 kcal, 10–12 g protein); vegetarian mushroom and bamboo bao (190–195 kcal, 5 g protein).
   - **Sweet Bao (IDs 87–90):** 95 g buns with sweet black sesame paste, chocolate ganache, Dajia taro paste, and creamy egg custard (240–270 kcal, 42–46 g carbs).
   - **Mantou (IDs 91–92):** 100 g unfilled brown sugar mantou (235 kcal, 49 g carbs) and cheese swirl mantou (255 kcal).
   - **Beverages (IDs 93–98):** 500 cc portions; sweet soy milk (185 kcal, 12.5 g plant protein); sugar-free soy milk (125 kcal, 13.5 g protein); rice peanut milk (米漿, 260 kcal, 51 g carbs); sweetened black tea (140 kcal, 35 g carbs).

6. **Bistro (IDs 99–162, 64 dishes)**
   - **Breakfast Combos (IDs 99–112):** Burger/sandwich + fried egg (110 kcal) + hash brown patty (150 kcal) + 300 ml milk tea (140 kcal).
   - **Burgers & Toasts (IDs 113–129):** Standard breakfast burger buns and 2-slice white toasts with fillings ranging from lean ham / pork floss to breaded fried chicken thighs.
   - **Chinese Omelets / Danbing (IDs 138–143):** Egg crepe roll (260 kcal base) with fillings (bacon, cheese, tuna, hash brown, grilled pork chop).
   - **Scallion Pancakes (IDs 158–162):** Flaky layered pancake (320 kcal base); with fried egg (410 kcal); breakfast sets include egg pancake + protein + 500 ml black tea.
   - **Snacks & Sides (IDs 144–150):** 2 turnip radish cakes (210 kcal); 6 chicken nuggets (270 kcal); 1 hash brown (150 kcal); 3 mini breakfast sausages (180 kcal).

---

### B. Fengyun Building (286 Dishes)

1. **You Ji Fast Food (IDs 1–23, 23 dishes)**
   - Rows 1–3, 6, 8–11, 13–14, 17, 19–23: Preserved official calories (310–800 kcal). Estimated protein, carbs, and fat to align within <1% of official calories.
   - Rows 4, 5, 7, 12, 15, 16, 18: Full estimates based on standard campus bento portions (250 g rice + 3 side dishes + fried chicken cutlet / thigh / stir-fried pork).
2. **Tong Shi Corner (IDs 24–42, 19 dishes)**
   - Healthy meal boxes:
     - Multigrain Rice Boxes (24–32): 200 g purple multigrain rice + 120 g steamed rosemary chicken breast or braised tofu + seasonal steamed vegetables + half egg.
     - Low-Calorie Konjac Noodle Boxes (33–38): 180 g konjac noodles (near-zero calorie base, ~15 kcal) with shredded chicken or tofu and clean dressings (140–260 kcal total).
     - Warm Salad Boxes (39–42): Fresh mixed greens with chicken breast or tofu and sesame or soy dressings.
3. **Love Curry (IDs 43–61, 19 dishes)**
   - Japanese curry rice (250 g rice + 150 g curry sauce) paired with simmered meats, panko-breaded tonkatsu, fried chicken cutlet, and soft tornado omelets (+100 kcal, 8 g protein, 7 g fat).
4. **Parson Pasta (IDs 62–133, 72 dishes)**
   - 100% official data preserved.
5. **Zhen Yu Pin Congee & Noodle (IDs 134–156, 23 dishes)**
   - Cantonese Congee (134–148): 500 ml rice porridge base (~200 kcal from rice) with fresh seafood, lean pork, beef slices, century egg, and sweet corn.
   - Pot-au-feu Yi-Mian Noodles (149–153): 60 g deep-fried yi-mian noodles (~300 kcal) with egg, fishcake, vegetables, and meat/seafood in savory soup.
   - Fried Noodles (154–156): 200 g yellow noodles stir-fried with shacha/garlic sauce, meat slices, and cabbage.
6. **Manikaba (IDs 157–177, 21 dishes)**
   - 100% official data preserved.
7. **Miss Charcoal Grill (IDs 178–185, 8 dishes)**
   - Rows 178–180, 185: Official data preserved.
   - Rows 181–184: Modeled as 250 g rice + 3 bento sides (~100 g carbs) + charcoal grilled meats (chicken tenders, pork belly, Taiwanese sausage, salted mackerel fillet).
8. **Braised Ruyi Fang (IDs 186–215, 30 dishes)**
   - Bento Rice Bowls (186–208): 250 g rice + sides + grilled pork neck, braised milkfish belly, salmon steak, roasted duck/chicken combo, and chicken cutlets.
   - Noodle Soups & Pho (209–215): Vietnamese style flat rice pho in savory broth (450–470 kcal) and fried yi-mian hot pot noodles.
9. **MN Tea Time & Tea Lounge (IDs 216–262, 47 dishes)**
   - Cup size: 500 cc.
   - Sweetness assumption: Full sugar (~9.5–10% sucrose = ~45–50 g carbs = 180–200 kcal) per SPEC instruction.
   - Categories:
     - Pure brewed teas (216–222): 195 kcal, 49 g carbs, 0 g protein, 0 g fat.
     - Winter melon drinks (223–227): 160–220 kcal (sweetened winter melon tea base).
     - Milk cap tea (228): Black tea topped with salted cream cheese foam (310 kcal, 12.5 g fat).
     - Creamer milk teas (247–252): Non-dairy creamer base adding 12–15 g fat; boba pearls add 70 g brown sugar tapioca (~120 kcal, 30 g carbs); egg pudding adds whole pudding (~60 kcal).
     - Fresh milk lattes (257–262): 150 ml whole cow milk adding 6 g protein, 6.5 g fat.
10. **Moni Burritos (IDs 263–286, 24 dishes)**
    - 100% official data preserved.

---

## 3. Confidence Classification & Low-Confidence Rows

- **High Confidence:** Assigned to all official canteen rows (137 Fengyun dishes) and standard single-item dishes with clear, unambiguous portions (e.g. standard bento boxes, congee bowls, single burgers, pure teas).
- **Medium Confidence:** Assigned to menu items that group multiple optional flavors or sauces into a single row, where the nutritional profile represents an average of the available options:
  - Bistro thin/thick slice toasts (IDs 132, 133): chocolate / peanut / strawberry / custard / garlic / vanilla spreads.
  - Bistro Chinese omelets (IDs 139, 140): ham / pork floss / sweet corn or bacon / cheese / hot dog.
  - Bistro teppanyaki noodles (ID 151): Italian tomato vs. black pepper sauce.
  - Bistro tea (ID 155): black tea vs. green tea.
  - Zhen Yu Pin fried noodles (IDs 154–156): shacha vs. garlic sauce.
  - MN Tea Time combo fruit teas (IDs 236–238, 243, 244): dual juice or green/black tea variants.
  - You Ji Fast Food light dishes (IDs 13, 14, 17, 19–21): small official portion sizes.
- **Low Confidence Rows:** **0 rows**. All dishes across both Xiao Chi Bu and Fengyun have clearly identifiable categories, ingredients, and portion models; no row is ambiguous enough to warrant a low-confidence label.

---

## 4. Input Problems Found (Read-Only Inputs Intact)

Per the SPEC rules, read-only inputs were never altered. All input anomalies discovered during analysis are documented below:

1. **Impossible Official Macro Consistency Discrepancy in `Fengyun.csv`:**
   - **Row 263 (`Moni Burritos` - `牛丼 Beef rice`):**
     - Source values: `calories = 604`, `protein = 34`, `carbs = 75`, `fat = 30`.
     - Calculated calories: $4 \times 34 + 4 \times 75 + 9 \times 30 = 136 + 300 + 270 = 706\text{ kcal}$.
     - Discrepancy: $+16.89\%$ over official calories.
     - Note: This is an upstream typographic error in the source canteen table (either 30 g fat was overestimated or official calories was recorded as 604 instead of ~704). Kept official values verbatim in `fengyun.csv` per binding SPEC rule.

2. **Missing Prices Across Multiple Vendors in `Fengyun.csv`:**
   - 119 out of 286 rows in `Fengyun.csv` have an empty `price` field.
   - Affected vendors include Parson Pasta (all 72 rows), Miss Charcoal Grill (rows 181–184), Manikaba (all 21 rows), MN Tea Time & Tea Lounge (row 240), and Moni Burritos (all 24 rows).
   - Preserved empty price string in `fengyun.csv` without fabricating prices, per SPEC instruction ("Never invent dishes, prices or shops").

3. **Official Calories Without Macronutrients in `Fengyun.csv`:**
   - 16 rows from `You Ji Fast Food` (IDs 1–3, 6, 8–11, 13–14, 17, 19–23) provided official calorie figures but left `protein`, `carbs`, and `fat` completely blank.
   - Kept official kcal and generated balanced macronutrient estimates matching official kcal within $< 1\%$.

4. **Unusually Low Official Calorie Figures for Rice Dishes in `You Ji Fast Food`:**
   - Rows 13, 14, 17, 19, 20, 21 in `Fengyun.csv` list official calories of only 310–380 kcal for rice dishes (e.g., 孜然雞肉串飯 310 kcal, 蛋蓋飯 380 kcal). Typical Taiwanese bento bowls are 550–800 kcal. This suggests the official survey recorded a snack portion or an incomplete calorie basis.

5. **Non-Integer Calories and Two-Decimal Macronutrients in Parson Pasta:**
   - Rows 62–133 in `Fengyun.csv` contain float calorie values (e.g., ID 62: `325.45` kcal) and two-decimal macro figures (e.g., `11.84` g protein, `67.36` g carbs). Preserved verbatim per SPEC rule.

---

## 5. Automated Verification Results (`check.py`)

The verification script `data-intake/nutrition/check.py` was executed. The exact console output is pasted below:

```
==================================================
Checking Xiao Chi Bu: /media/karl-kulus/Data/NTHU-BITE/data-intake/nutrition/xiaochibu.csv
==================================================
Total rows: 162 (expected 162)
Unique IDs check: PASS (162 unique matching IDs)
Macro consistency violations (>12%): 0
Macro consistency check: PASS (all rows within +/-12%)
Low confidence rows: 0
Xiao Chi Bu check: ALL PASS

==================================================
Checking Fengyun: /media/karl-kulus/Data/NTHU-BITE/data-intake/nutrition/fengyun.csv
==================================================
Total rows: 286 (expected 286)
Unique IDs check: PASS (286 unique matching IDs)
Basis distribution: 137 official, 149 estimate
Empty price rows (preserved from input): 119
Estimated rows macro consistency violations (>12%): 0
Estimated macro consistency check: PASS (all estimated rows within +/-12%)
Official upstream input discrepancies (>12% in source Fengyun.csv): 1
  - Row 263 (Moni Burritos - Beef rice): official kcal=604.0, 4P+4C+9F=706.0 (+16.9% discrepancy in source)
Low confidence rows: 0
Fengyun check: ALL PASS

==================================================
OVERALL SUMMARY
==================================================
Xiao Chi Bu: 162 rows, 0 low confidence
Fengyun: 286 rows (137 official, 149 estimated), 0 low confidence
Upstream input discrepancies noted: 1 rows
ALL SPEC CRITERIA SATISFIED SUCCESSFULLY!
```
