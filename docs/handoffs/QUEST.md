# QUEST handoff

## 01 - Economy v2 backend

Files: `backend/app/modules/progression/{rules,service,router,schemas}.py`, `backend/app/modules/club/avatar_catalog.py`
(new `SHOP_COLORS`, appended after existing colours; tint-only, no GLB work), `backend/tests/test_progression*.py`, `docs/API.md`.
No migration. Routes live under the existing prefix `/api/v1/progress` (the brief said `/progression`).

- `LEVEL_FACTOR` 25 (levels are recomputed from the ledger, nothing stored). Locks: cyan L3, tomato L6, forest L9.
- Daily claim: `Ledger(kind="daily", ref=<Taipei date>, xp=0, coins=reward, data={"streak": n})`.
- Shop: pool = every `UNLOCKS` shop entry (9: old `stripe_knit:tomato` 100 coins + 8 new:
  `tee:mint`, `shirt:butter`, `cardigan:mocha` Common 60; `hoodie:ocean`, `blazer:burgundy`, `sneakers:sunset` Rare 120;
  `varsity:aurora`, `blazer:midnight_rose` Epic 240). Daily picks `random.Random(date).sample(sorted(pool), 4)`.
- Existing tests edited to match: curve values (50 -> 25 factor), level-2 width 50, rarity-claim test XP seed,
  concurrent-purchase test uses today's shop key, and two "common must be unlocked / epic not for sale" assertions now exempt shop-rule items.

POST /progress/daily/claim:
`{"day": 1, "coins": 10, "streak": 1, "next_claim_date": "2026-12-02"}`

GET /progress/shop:
`{"date": "2026-12-05", "refreshes_at": 1796486400, "items": [{"key": "tee:mint", "item": "tee", "color": "mint", "label": "T-shirt · Mint", "rarity": "common", "price_coins": 60, "owned": false, "icon": "item_tee"}, ...4 items]}`

GET /progress/me adds `"daily": {"claimed_today": false, "day": 1, "coins_today": 10}`.

Not run: manual/device check; client icons for new colourways (client untouched).
Risk: shop-only Common items are locked, so any client logic assuming "Common = free" needs a look.

## 02 - Client: shop + check-in

Files: `apps/client/src/api/progress.ts` (`shop()`, `claimDaily()`, `daily` type), `src/profile/ProfileBento.tsx` (two 44pt round buttons: shirt = Studio, cart = shop),
`src/progress/ShopSheet.tsx`, `src/progress/DailyCheckIn.tsx` (new), `app/(tabs)/profile.tsx` (wiring; check-in card sits above the social totals, owner view only).
- ShopSheet is mounted only while open (fresh data each open). Buy -> refetch shop + balance; server error text shown; "Wear it" opens Studio after a purchase.
- "Come back for +Y" uses a client copy of `DAILY_REWARDS` (marked shortcut in code); 409 on claim is swallowed and state refetched.
- Studio lock state: driven purely by `unlocked` from `/progress/collection` (`locks.ts`), no "Common = free" assumption, so shop-only Common/Rare/Epic colourways show locked until bought. Not seen live.
- Checks: `tsc --noEmit` pass; eslint (listed dirs) pass; `npm test` 144/144 pass.
- Not run: manual web check (make dev, 1440x900 / 390x844). Shop colourway icons rely on `item_*` icons already generated (shown as the base item).
- Follow-up: DailyCheckIn text, border and streak dots now use inkOn(palette.amber) (dark onAccent) instead of colors.ink; tsc + eslint pass.
