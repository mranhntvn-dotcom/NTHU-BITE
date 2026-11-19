# BIBI-RANK briefs

Task: Bibi returns real meals that fit the whole request, ranked by how well they match, instead
of the cheapest catalog rows. Owner: Food feature, leader direct assignment, no Issue. Branch
`sprint/2026-11-12`. Handoff: `docs/handoffs/BIBI-RANK.md` (create from
`templates/HANDOFF_TEMPLATE.md`; each brief appends its section).

**Status: APPROVED 2026-11-14** (leader; `DECISIONS.md` "Bibi best-match ranking — 2026-11-14").
Brief 01 changes the shared `POST /food/bibi` contract as described below.
Feature freeze is 2026-12-10.

## Why (measured 2026-11-14)

The "exhausting day" prompt below (821 chars) currently:
- is cut at 500 chars by the client (`BibiSearch.tsx:145` `maxLength={500}`) and rejected with
  422 by the API (`BibiRequest.prompt` max 500);
- loses the NT$100 floor ("NT$100–200" → local parser: no budget; agy: `max_price_twd=200` only);
- returns five NT$5 add-ons (`Taro Balls Add-on`, `Noodle Substitution Upgrade`, ...) because the
  only order is cheapest-first and add-ons/drinks are treated as meals;
- ignores "I love meat", "not too spicy or oily", "traditional from Taiwan", "something new".

The catalog already holds what is needed: `Category:` in each description (`addon` 110,
`drink`/`drinks` 116, `dessert` 43) and `Cuisine:` (`taiwanese` 568, `japanese` 105, ...), read
with `field_of` (`food/taste.py:33`). `TasteProfile` (`food/taste.py:60`) already knows recent
dishes, visited stalls and want-to-try stalls.

Test prompt (use verbatim in tests, called EXHAUSTED below):

> Today has been a really exhausting day. I just finished a long day of classes at university, and I realized I haven't had a proper meal since this morning. I'm really hungry, but I have no idea what to eat.
>
> I'm currently living in Taiwan, and I want to try something delicious and affordable for a university student. I love dishes with meat, but I don't like food that is too spicy or oily. My budget is around NT$100–200 for one meal.
>
> I'm trying to decide between rice dishes, noodles, street food, or something traditional from Taiwan. I also want to try something new instead of eating the same food every day.
>
> If you were my personal food advisor, what three dishes would you recommend? Please explain why you chose them, describe their flavors, and help me decide which one would be the best choice for me today.

| Brief | Goal | Depends on |
|---|---|---|
| 01 | Backend: richer intent, meal-only filter, best-match ranking, reasons, tests, docs | none |
| 02 | Client: new types, 1000-char box, reason chips | contract below (can run with 01) |

## Contract (both briefs)

`BibiRequest.prompt`: 1–**1000** chars (was 500). `limit` unchanged.

`BibiIntent` gains (all required in the JSON schema so agy always fills them):
- `min_price_twd: int | null` (1–3000, strict). Must be ≤ `max_price_twd` when both are set.
- `cuisine: "taiwanese" | "japanese" | "korean" | "western" | "chinese" | "thai" | null`. Soft: boosts, never filters.
- `prefer: list[str]` max 5, each 2–30 chars `[a-z -]`. Soft words that boost a dish when found in its name or description (e.g. `chicken`, `beef`, `pork`, `braised`, `grilled`).
- `avoid: list[str]` max 5, same shape. Soft words that push a dish down when found in its **name** (e.g. `spicy`, `chili`, `fried`, `crispy`, `mala`).
- `novelty: bool`: the user asked for something new or different.
- `order`: `"best_match" | "price_asc" | "random"`. **Default `best_match`.** `price_asc` only when the user asks for the cheapest; `random` as before.

`BibiResponse` gains `reasons: list[list[str]]`, the same length and order as `dishes`. Each
inner list has 0–3 short English facts the server checked, e.g. `"within NT$100–200"`,
`"has chicken"`, `"Taiwanese"`, `"new stall for you"`. Never advice, flavor or health claims.

Everything else is unchanged: allergens still return no dishes, invalid numbers still return no
dishes, providers still cannot weaken diet/budget/protein, and spice/texture stay
"unverified" warnings (ranking by name words does not verify them).

---

## BRIEF 01 — backend

**Goal.** `/food/bibi` reads ranges, preferences and "something new", leaves out add-ons, drinks
and desserts unless they were asked for, and ranks the remaining dishes by best match with
short reasons.

**Acceptance.**
1. EXHAUSTED (1000-char limit) is accepted. With a monkeypatched agy intent
   `{min 100, max 200, prefer [chicken, beef, pork, duck, lamb], avoid [spicy, chili, fried, oily], cuisine taiwanese, novelty true, order best_match}`
   on a menu fixture that also holds NT$5 add-ons, drinks, a `Spicy Fried Chicken Rice` and meatless dishes, the top 5:
   - contain no `Category: addon|drink|drinks|dessert` dish;
   - are all priced 100–200;
   - each contain a `prefer` word; `Spicy Fried Chicken Rice` ranks below every dish without an `avoid` word;
   - have at most 2 dishes from one stall (`vendor_of`);
   - each have ≥1 reason; the response still warns that spice could not be checked.
2. The **local parser alone** (agy off) on EXHAUSTED gives `min_price_twd=100`, `max_price_twd=200`,
   `prefer` = the five meat words (from "meat"), `avoid` includes `spicy`, `novelty=true`,
   `order=best_match`. The long story no longer turns the whole prompt into `unrecognized`
   just because it has more than 4 leftover words: preferences and range are read first, and
   leftovers only go to `query` when ≤ 4 words (as today).
3. Range forms read by the local parser: `NT$100–200`, `100-200 TWD`, `$100 to $200`,
   `between 100 and 200 (twd|dollars|nt)`, `budget is around NT$150` → max 150. A range needs a
   currency marker or a budget/price/spend word in the same sentence ("3 to 5 dishes" is not a
   price). `min > max`, 0, or > 3000 → `invalid_numeric_constraint` → no dishes.
4. `drink`, `tea`, `coffee`, `juice`, `dessert`, `sweet`, `boba`, `add-on`, `extra`, `topping` in the prompt
   (or a matching `query`) keep those categories in the results. Otherwise they are excluded.
5. `constrained_intent`: `min_price_twd` = the higher of model/local; `prefer` and `avoid` = local
   words first, then model words, deduped, max 5; `novelty` = either is true; local `cuisine` wins
   when set; local `order` `price_asc`/`random` wins over the model's `best_match`.
6. `order=price_asc` and `order=random` behave exactly as today (after the meal-only filter).
7. `novelty=true`: a dish the caller logged in the last 14 days ranks below an equal dish they
   have not; a stall the caller never logged gets a "new stall for you" reason. Only the caller's
   own logs are read (`build_profile(db, user.id)`).
8. All existing `tests/test_bibi.py` tests pass. Change only tests that encode the old
   cheapest-first order or the 500 limit, and list them in the handoff.

**Ranking (best_match).** Run the existing `dish_query(...)` with diet, `min_price_twd`,
`max_price_twd`, tag and query as hard filters, plus the meal-only filter. Score each candidate in Python:

| Signal | Points |
|---|---|
| each distinct `prefer` word in name or description | +3 |
| each distinct `avoid` word in name | −3 |
| `Cuisine:` equals `cuisine` | +1.5 |
| budget fit: inside [min, max] → +1; only max → `+price/max` when price ≥ 0.5·max, else 0 | 0..+1 |
| `TasteProfile.affinity(dish)`, clamped to [−1, 1] | −1..+1 |
| novelty: stall never logged +1; dish logged in last 14 days −2 | −2..+1 |

Sort by score desc, then price asc, then id asc (deterministic). Then pick top `limit` with at
most 2 per stall, filling from the remaining dishes if fewer than `limit` qualify. `total` stays
the number of hard-filter matches. Comment the in-Python scoring:
`# shortcut: scores every filtered row in Python (≤ ~1.1k dishes); move to SQL if the catalog grows 10×`.

**Reasons.** Build from the signals that fired, in this order, max 3: budget
(`"within NT$100–200"` / `"under NT$200"`), first matched prefer word (`"has chicken"`),
cuisine (`"Taiwanese"`), novelty (`"new stall for you"`). Reuse the wording style of
`taste.reasons` (`food/taste.py:116`).

**Allowed files.**
- `backend/app/modules/food/bibi.py`
- `backend/app/modules/food/bibi_rank.py` (new: scoring, meal-only filter, reasons; keeps `bibi.py` from growing past ~500 lines)
- `backend/tests/test_bibi.py`
- `docs/API.md` (the `POST /food/bibi` row, line ~147)
- (`DECISIONS.md` entry already written by the lead; do not edit)
- `docs/handoffs/BIBI-RANK.md`, `docs/handoffs/INDEX.md` (one line)

**Reuse.**
- `dish_query` `food/repository.py:15` (already supports `min_price_twd`).
- `field_of`, `vendor_of`, `build_profile`, `TasteProfile.affinity` in `food/taste.py`.
- `local_intent` `bibi.py:138`, `constrained_intent` `bibi.py:311`, `invalid_numeric_constraint` `bibi.py:123`, `INSTRUCTIONS` `bibi.py:204`.
- Test helpers in `tests/test_bibi.py` (`provider(...)`, `generated(...)`, `menu` fixture).

**Steps.**
1. Contract: extend `BibiIntent`, `BibiRequest`, `BibiResponse` as above. The agy JSON schema
   comes from `BibiIntent.model_json_schema()`, so it updates by itself; extend `INSTRUCTIONS`
   with one sentence each for `min_price_twd`, `cuisine`, `prefer`, `avoid`, `novelty`,
   `best_match` (keep "Never return menu records or advice"). Gemini path: same schema, same rules.
2. `local_intent`: read ranges and "around X" before `BUDGET`; map `meat|meaty` → the five meat
   words, plus literal meat/cooking words found (`chicken beef pork duck lamb fish salmon shrimp
   braised grilled`); map negated `spicy|chili|oily|greasy|fried` (after `not|no|don't|without|avoid|too`)
   to `avoid` (`oily|greasy` → `fried`); `new|different|never tried|something else` → `novelty`;
   `taiwan|taiwanese|traditional` → `cuisine="taiwanese"`; `cheapest` → `price_asc`.
   Negation that was turned into `avoid` no longer adds `unrecognized` by itself.
3. `bibi_rank.py`: `meal_only(dishes, prompt, intent)`, `score(dish, intent, profile)`,
   `pick(scored, limit)` (2-per-stall), `reasons_for(dish, intent, profile)`.
4. `search`: after the allergen/invalid gates, build the query, apply meal-only, then branch on
   `order`. Fill `reasons` for every order (empty lists allowed for `random`).
5. Tests for acceptance 1–8; keep them hermetic (monkeypatch agy, no network).
6. Docs: update the `docs/API.md` row (1000 chars, new intent fields, `best_match`, `reasons`).
7. Manual (optional, agy on PATH): EXHAUSTED through the real endpoint; record time, intent and
   the five dishes in the handoff.

**Checks.**
- `cd backend && ../.venv/bin/python -m pytest tests/test_bibi.py -q`
- `cd backend && ../.venv/bin/python -m pytest -q` (full; report the count)
- `cd backend && ../.venv/bin/ruff check app/modules/food/bibi.py app/modules/food/bibi_rank.py tests/test_bibi.py`

**Stop if.** A non-Bibi test fails; `build_profile` cost makes `/food/bibi` noticeably slower
(> 300 ms extra on the real DB); agy rejects the larger schema; a change outside Allowed files
seems needed.

---

## BRIEF 02 — client

**Goal.** The Bibi box accepts long stories and shows why each dish was picked.

**Acceptance.**
- `BibiSearchResult` matches the contract (`intent` new fields, `order` union, `reasons`); `tsc` passes.
- Input `maxLength={1000}`; from 800 chars a small counter `"<n>/1000"` shows (accessible label "characters used").
- Each dish shows up to 2 reasons as small chips under the card (English, `accessibilityLabel`
  "Why Bibi picked this: <reasons>"). No chips when the list is empty.
- Footer adds `"Ranked by best match · "` when `intent.order === 'best_match'`.
- No overflow at 390 px in Day and Night themes.

**Allowed files.**
- `apps/client/src/api/bibi.ts`
- `apps/client/src/components/BibiSearch.tsx`
- `docs/handoffs/BIBI-RANK.md`

**Reuse.** Existing chip/tag style in `BibiSearch.tsx` (idea chips from commit `39dd96a`) and
shared tokens; dish list render `BibiSearch.tsx:171`, footer `:177`, input `:145`.

**Checks.**
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/api/bibi.ts src/components/BibiSearch.tsx`
- `cd apps/client && npm test`

**Stop if.** Another caller of `BibiSearchResult` breaks; the change needs shared component or token edits.
