# T06 — Stall Chinese names and map positions in venue data

**Why.** Turn the survey (T05) into data the app can serve, the same way opening hours already
work: optional keys in `docs/data/nthu-venues.json`, read by `backend/app/modules/food/hours.py`,
**no database schema change**.

**Contract change (additive).** `GET /food/shops` and `GET /food/canteens` gain optional fields.
Anh approves it in the PR; update `docs/API.md` in the same PR.

## Do
1. Venue data (`docs/data/nthu-venues.json`), from `docs/data/canteen-survey.csv`:
   - shop `name`: append ` · <中文>` for the stalls that got a Chinese name. **Keep the English
     part unchanged**: dishes find their stall by the `[English]` prefix.
   - shop `map`: `{"x": 2, "y": 0, "w": 2, "h": 1}` in a 10 × 10 grid of that shop's `floor`.
   - canteen `floors`: `["1F", "2F"]`; optional canteen `map` pin `{"x": 4, "y": 6}` on the campus
     map (10 × 10 grid, see T07).
2. Backend: read and validate these keys next to the hours logic (integers, inside 0–10,
   `x + w ≤ 10`, `y + h ≤ 10`, floor matches `FLOOR`, no two stalls overlap on one floor).
   Bad data fails at startup with a clear message, like bad hours do.
3. Expose: `Shop.map` (object or null) and `Canteen.floors`, `Canteen.map` (or null).
4. Tests in `backend/tests/` : valid data served; each invalid case rejected; a shop without
   `map` returns null; stall `[English]` prefix matching still finds its dishes.
5. Client types in `apps/client/src/api/types.ts` (optional fields only).

## Don't
Touch the DB schema or migrations, rename English shop names, invent positions not in the survey.

## Done when
Backend tests pass; `GET /food/shops?canteen_id=1002` returns `map` for surveyed stalls.
Commit: `Food: serve stall Chinese names and floor-map positions from venue data`
