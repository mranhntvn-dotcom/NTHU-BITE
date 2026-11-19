# T05 — Canteen field survey (human)

**Why.** The map needs real data that is not in the app: where each stall stands, and the
Chinese names of 12 stalls. No agent can invent this; inventing it would show wrong locations.

Missing Chinese names (2026-11-14): McDonald's, FamilyMart Shuimu, Haofu Curry, Ichi-Ban,
Han Cheng Cuisine, Su Beef Noodles, Bao So Hard, Bistro, 7-ELEVEN Xiao Chi Bu, Sandwich Express,
Ginzeng, Touch Cafe.

## Do (one visit per canteen: Xiao Chi Bu 小吃部, Shuimu 水木, Fengyun 風雲樓)
1. Photograph each floor from the entrance, and every stall signboard (front, readable).
2. Sketch each floor on paper: outer wall, entrances, stairs, and a box per stall.
   Put the sketch on a 10 × 10 grid so each stall gets `x, y, w, h` in grid cells.
3. Fill one row per stall in `docs/data/canteen-survey.csv`:
   `shop_id,canteen_id,floor,name_en,name_zh,x,y,w,h,photo_file,notes`
   (`shop_id` from `docs/data/nthu-venues.json`; new stalls: leave empty, write the name).
4. Photos stay in `.local/survey/` (git-ignored). Never commit photos of people.

## Done when
Every stall in the three canteens has a row with floor and grid box; the 12 names above are
filled or marked "no Chinese signboard". Commit: `Data: canteen survey with stall positions`
