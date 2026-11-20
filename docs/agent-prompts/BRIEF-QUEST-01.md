# BRIEF-QUEST-01 — Economy v2 backend: daily check-in, faster early levels, daily shop

**Task:** QUEST (leader approved the economy proposal on 2026-11-20). Branch `feature/demo-polish`. **Owner:** Sonnet implementer. This is an approved shared API change: update `docs/API.md`.

## Goal
New users should earn something within minutes and have a reason to come back each day. Today only 1 item is for sale, and locks need level 5–15 or 30 gold stamps.

## Acceptance
1. **Daily check-in**
   - `POST /api/v1/progression/daily/claim` → `{day: 1..7, coins: int, streak: int, next_claim_date: "YYYY-MM-DD"}`.
   - One claim per Taipei date. A second claim the same day returns 409 "Already claimed today".
   - Rewards by streak day 1–7: `10, 15, 20, 25, 30, 40, 60` coins. Day 8 starts again at day 1. Missing a Taipei day resets the streak to day 1.
   - Store each claim as a `Ledger` row (`kind="daily"`, `ref=<Taipei date>`, `xp=0`); the existing unique constraint prevents double claims. **No schema/migration change.**
   - `GET /progression/me` adds `daily: {claimed_today: bool, day: int, coins_today: int}`. `day` is today's streak day if claimed, else the day a claim would give.
2. **Faster early levels**
   - Set `LEVEL_FACTOR` from 50 to 25 (level 2 = 50 XP, level 5 = 500 XP, level 10 = 2250 XP).
   - Level locks move earlier: `varsity:cyan` → level 3, `varsity:tomato` → level 6, `stripe_knit:forest` → level 9.
   - Every level-up still grants `LEVEL_COINS`. Check that existing ledger-derived levels just recompute (no stored level).
3. **Daily rotating shop**
   - `GET /progression/shop` → `{date, refreshes_at (unix seconds, next Taipei midnight), items: [{key, item, color, label, rarity, price_coins, owned, icon}]}`.
   - 4 items per Taipei date, picked deterministically from the shop pool by a hash of the date. Same date → same list for every user. Owned items stay in the list, marked `owned: true`.
   - Pool = every `UNLOCKS` entry with rule kind `"shop"`. Add **8 new shop-only colourways** on existing catalog items so the pool has ≥ 9 entries: prices Common 60, Rare 120, Epic 240. Pick colours that do not already exist on that item.
     - These must be colour ids that are **new to that item**. Never lock a colour users can already wear.
     - Read how `avatar_catalog.py` defines colours (`item(...)`, `clothing_item(...)`, tint lists). If a new colour only needs a catalog tint entry, add it. If it needs GLB/texture work, **stop** and report.
   - `POST /shop/{key}/buy` additionally rejects keys not in **today's** shop with 409 "Not in today's shop". Keep the existing checks (owned, too few coins). Allow Epic shop items (today only Common/Rare can be bought).
4. All values live in `rules.py`. Routers hold no economy numbers.

## Allowed files
- `backend/app/modules/progression/rules.py`, `service.py`, `router.py`, `schemas.py`
- `backend/app/modules/club/avatar_catalog.py` (new colour entries only)
- `backend/tests/test_progression*.py` (add or extend; find the existing progression tests first)
- `docs/API.md` (progression section)
- `docs/handoffs/QUEST.md` (create; section "01")

## Reuse
- `service.buy` `backend/app/modules/progression/service.py:433`, `grant`, `award_unlock`, `balances`, `collection`.
- `rules.UNLOCKS`, `LEVEL_FACTOR`, `level_for_xp` in `rules.py`.
- Taipei date helpers: `local_date` / `now_seconds` in `backend/app/modules/club/service.py` (or the progression module's own helper if one exists).
- Rate limiting pattern: `limited(buy_limiter, user.id)` in `router.py`.

## Checks
- `.venv/bin/python -m pytest -q backend/tests` (whole backend suite; report counts)
- New tests:
  - Check-in: double claim → 409; day 1→2 across consecutive dates; a gap resets to day 1; day 8 wraps to day 1.
  - Shop: deterministic per date; 4 items; buy rejects off-rotation keys; buy works for Epic.
  - Levels: the new curve; level locks open at levels 3, 6 and 9.
  - Inject time/clock the way existing progression tests do. Do not sleep.
- `cd apps/client && npx tsc --noEmit` must still pass (the client is untouched here).

## Stop if
- A new colour needs mesh/texture work.
- Changing `LEVEL_FACTOR` breaks stored data, not just recomputed values.
- Any migration seems needed.

## Handoff
`docs/handoffs/QUEST.md`, section "01". Include the exact JSON of both new responses. **Depends on:** none.
