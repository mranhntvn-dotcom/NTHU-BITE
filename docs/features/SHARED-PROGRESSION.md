# BITE Progression: user flow, rewards and the flex loop

Date: 2026-11-12. Direct leader decision in a Claude Code conversation (no GitHub Issue).
Task reference: SHARED-PROGRESSION. Status: **APPROVED by the leader** (scope: the full system;
the 11-18 feature freeze moves; see `DECISIONS.md` 2026-11-12). Contract section 6 is frozen for
the sprint; changing it needs the leader.

## In short

- **Why people come back:** self-expression (a 3D avatar that shows off rare outfits) and friendly
  rivalry (levels, stamps, leaderboards). These are the esteem and self-actualization levels of
  Maslow's hierarchy.
- **How:** every feature produces **progress**: XP, Bite Coins, Food Stamps and quest steps. Progress
  unlocks **rarity**: outfits, colorways, frames and badges. Rarity is shown where others look:
  Profile, Table lobby, Feed and leaderboards.
- **Fairness:** common rewards come from any activity. Epic and Legendary rewards count only
  **verified** actions (GPS- or attendance-confirmed Together meals, photo-backed meals,
  gold stamps, pair streaks). Self-reported logs are capped at 3 a day.
- **Privacy:** each person chooses what others can see (section 5). Calories and spending are
  never public.

## 1. User flow

### First session (about 3 minutes)
1. Launch intro, then sign up.
2. **Avatar Studio:** pick a body, hair and a starter outfit. Every Common item is free. The Studio
   shows locked Rare, Epic and Legendary items with their unlock rule ("Collect 15 dish
   stamps"). This shows the goal on day one.
3. **Discover:** the hero shows **Today's 3 quests** as order tickets and the Bibi suggestion.
4. **First meal:** choose a dish (Discover, Bibi or Planner), eat, then **log it**. A **reward receipt**
   prints: +XP, the first **Food Stamp**, quest progress, and Level 2.
5. The **Food Passport** opens with one stamp on the page and a dashed outline for the next ones.

### Daily loop
```text
open app → Today's quests (Discover hero) → decide (Discover / Bibi / Planner)
  → eat alone (log) or together (Table → confirm attendance) → add a photo
  → reward receipt (XP, coins, stamp, quest ticks) → maybe an unlock
  → equip it (Studio) → others see it (lobby, profile, feed) → rivalry (leaderboard)
  → evening: Night Market theme, plan tomorrow in Planner (a quest)
```

### Weekly and monthly loops
- **Weekly quests** reset on Monday at 00:00 Taipei time. Examples: join a table, collect 3 new
  stamps, keep a pair streak for 5 days.
- **Season** = one calendar month (Taipei). Season XP feeds the season leaderboard (friends,
  faculty, campus) and a **season-exclusive colorway** at the season tiers. On the last day, a
  reminder shows "2 days left".

### How each feature feeds the others

| Feature | Gives progress | Receives from progress |
|---|---|---|
| Discover / Bibi | A "try something new" quest, new dish stamps | Hero shows quests; dish cards show "new stamp" |
| Planner | "Plan tomorrow" and "stay within budget" quests | Plan receipts show the XP preview |
| Meal log (Club) | XP (max 3 a day), paper stamps | Reward receipt |
| Photo / capture | Photo bonus; upgrades a stamp to **gold** | Memories album |
| Social feed | Post XP (max 2 a day), "share a story" quest | Author chip shows level and rarity frame |
| Together tables | Verified meal XP, gold stamps, pair streak | Lobby nameplate shows level, frame, outfit |
| Streaks | Milestone XP at 3, 7, 14 and 30 days | Streak-locked Epic and Legendary items |
| Avatar Studio | — | Spends coins (shop); equips unlocks |
| Profile | — | Shows level, collection, stamps, badges (visibility rules) |
| Leaderboard | — | Season and all-time ranks |

## 2. Economy

### XP and level
- XP needed to reach level `L`: `50 × L × (L − 1)` (L2 = 100, L3 = 300, L5 = 1,000, L10 = 4,500,
  L20 = 19,000). Maximum level 50.
- XP is an append-only server ledger with an idempotency key, so the same action is never
  counted twice. The existing `cp` shown by `/club/stats` becomes an alias of the total XP.

| Action | XP | Limit |
|---|---|---|
| Log a meal (self-report) | 10 | Counts the first 3 a day (Taipei day) |
| Meal with a photo on the same day | +15 | Once per meal |
| Together meal, attendance confirmed (verified) | 40 | Per confirmed participant, per meal |
| New dish stamp / new venue stamp | 25 / 40 | First time only |
| Stamp upgraded to gold (verified) | 25 | First time only |
| Social post | 5 | 2 a day |
| Pair streak milestone 3 / 7 / 14 / 30 days | 50 / 100 / 200 / 500 | Once per pair per milestone |
| Daily quest / weekly quest | 30 / 120 | When claimed |
| Achievement tier | As defined per achievement | Once |

### Bite Coins
- Earned from daily quests (10), weekly quests (50) and each level-up (`20 × new level`).
- Spent **only** in the Studio shop, on **Common and Rare** items. Epic, Legendary and Seasonal
  items can never be bought; this keeps them a real achievement.

### Food Stamps
- **Dish stamp:** the first logged meal of a dish. **Venue stamp:** the first logged meal at a canteen.
- **Tier:** `paper` when the stamp comes from a self-reported log. `gold` when at least one meal for it was
  verified (a confirmed Together meal, or a meal with a photo the same day).
- **Milestones:** dish stamps 5 / 15 / 30 / 60; venue stamps 3 / all current venues; gold stamps
  5 / 15 / 30. Each milestone grants XP and possibly an unlock (section 3).

### Quests
- Quest definitions live in code, in a pool. Each user gets **3 daily** and **3 weekly** quests. The pick
  is deterministic from user, period and pool (stable across reloads; fair, no rerolls).
- Progress is computed on the server from real events. The client never reports progress.
- The quest is `active`, then `completed`, then the user **claims** it (`claimed`), which prints the
  reward receipt. Unclaimed completed quests are auto-claimed at reset, so nothing is lost.
- Daily pool (examples): log a lunch; try a dish you have never logged; eat at a different canteen
  than yesterday; post a food story; plan tomorrow in Planner; add a meal photo.
- Weekly pool (examples): join or host a table; collect 3 new stamps; earn 2 gold stamps; log
  meals on 5 different days; keep any pair streak alive for 5 days.

### Achievements (badges)
Tiered bronze / silver / gold, for example: Explorer (dish stamps), Regular (days with a meal),
Table host (tables hosted with confirmed attendance), Storyteller (posts), Night owl
(meals logged after 21:00, verified only for gold). They extend the existing `badges` list.

## 3. Rarity and the collection

| Rarity | Frame color (day / night) | How to unlock | Examples |
|---|---|---|---|
| Common | ink / paper | Free from the start | Every current basic item and colorway |
| Rare | forest / cyan | Shop (coins) or level 5 / 10 / 15 | Varsity jacket colorways, striped knit "tomato" |
| Epic | amber / neon amber | Stamp milestones, streak 14, 5 gold stamps | "Night Market neon" hoodie, "Shuimu stamp" tee |
| Legendary | tomato / neon pink | Verified-heavy: 30 gold stamps, all venues gold, 30-day pair streak | "Golden" NTHU graduation gown + cap |
| Seasonal | pink / lantern | Season tier in that month only | Monthly colorway |

- Each unlockable has a **key**: an item, or an item plus a colorway. New rare looks are new
  **colorways** of existing meshes (`swatch` in `avatar_catalog.py`), so they need no new 3D asset.
- **Server enforcement:** saving the avatar (`PUT /club/character` and the wardrobe equip routes)
  rejects a locked key with **422** and the message `This item is locked. <unlock rule>`.
- **Rarity frame:** a person's frame is the highest rarity they are wearing.

## 4. Flex surfaces

- **Profile:** a level ring around the photo, the rarity frame on the avatar tile, a collection
  counter (`23 / 61`), a stamps strip and the badge shelf.
- **Table lobby:** the nameplate under each avatar shows the level and the rarity frame.
- **Feed:** the author chip shows the level and a frame dot.
- **Person profile (visitors):** the same as Profile, filtered by visibility.
- **Leaderboard:** season or all time, and friends, faculty or campus.
- **Unlock moment:** a reward receipt prints, the avatar spins once to show the new item, and
  there is an "Equip now" button. With reduced motion, a static receipt is shown.

## 5. Visibility (per user, in Settings › Privacy)

| Toggle | Default | Shown to others when on |
|---|---|---|
| `show_level` | on | Level and the level ring |
| `show_collection` | on | Rarity frame, collection counter, unlocked items |
| `show_stamps` | on | Stamp count and venue stamps (no dates) |
| `show_badges` | on | Badge shelf |
| `show_streaks` | off | Pair streak counts (the partner's name only if the partner also allows it) |
| `leaderboard_opt_in` | off (existing) | Campus and faculty boards. The friends board shows mutual friends who have `show_level` on |

Calories, spending and meal history are never public, whatever these settings are. Hard blocks
hide everything, as they do today.

## 6. API contract v1 (frozen for the sprint)

All routes are under `/api/v1/progress`, authenticated, with the existing error shape. Rewards are computed
and granted only on the server.

- `GET /me`: returns `{level, xp, xp_into_level, xp_for_next_level, coins, season: {id: "2026-11",
  xp, tier}, stamps: {dishes, venues, gold}, collection: {unlocked, total}, unseen_unlocks: [Unlock]}`.
- `POST /me/seen`: body `{keys: [str]}`; marks unlocks as seen and returns `204`.
- `GET /quests`: returns `{daily: [Quest], weekly: [Quest], resets: {daily: ts, weekly: ts}}`.
  A `Quest` is `{id, period: "daily"|"weekly", title, description, progress, target,
  status: "active"|"completed"|"claimed", reward: {xp, coins}}`.
- `POST /quests/{id}/claim`: returns `{quest, granted: {xp, coins}, level_before, level_after,
  unlocks: [Unlock]}`. Errors: **409** if the quest is not completed or already claimed; **404** if it is unknown or not
  assigned to the user.
- `GET /stamps`: returns `{venues: [{canteen_id, name, tier: "none"|"paper"|"gold", first_at}], dishes:
  [{dish_id, name, canteen_name, tier, first_at}], milestones: [Milestone]}`. A `Milestone` is `{id, label,
  progress, target, reached, reward: {xp, unlock_key|null}}`.
- `GET /collection`: returns `{items: [{key, item, color, slot, label, rarity, unlocked, equipped,
  rule: {kind: "default"|"shop"|"level"|"milestone"|"achievement"|"streak"|"season", text, progress,
  target}, price_coins}]}`. `price_coins` is null unless `rule.kind = "shop"`.
- `POST /shop/{key}/buy`: returns `{key, coins_left}`. Errors: **409** if it is already owned or the user has too few coins;
  **422** if the item is not for sale; **404** if the key is unknown.
- `GET /achievements`: returns `[{id, label, tier: null|"bronze"|"silver"|"gold", progress, next_target}]`.
- `GET /leaderboard?scope=friends|faculty|campus&period=season|all`: returns `{items: [{rank,
  user_id, display_name, level, frame, xp, is_self}], self_rank}`. Campus and faculty boards include only
  opted-in users. The friends board includes mutual follows that have `show_level` on.
- `GET /visibility`, `PUT /visibility`: read and write the section 5 flags.
- `GET /users/{id}/public`: returns `{level?, frame?, collection?, stamps?, badges?, streaks?}`. A field is
  present only when that flag is on; there is **404** for blocked or unknown users, like person profiles.
- An `Unlock` is `{key, label, rarity, source_text}`.
- `rarity` and `frame` values are **lower case** everywhere in this API: `common`, `rare`, `epic`,
  `legendary`, `seasonal` (clarified 2026-11-12 after the contract test run).
- Leveling up, an unlock or a completed quest creates a notification through the existing notifications module.
- Rate limits: claim and buy, 30 a minute per user. Quest claims are idempotent under retries
  (the second claim returns 409 and grants nothing).

## 7. Front-end design language

- **Day: "Receipt".** Meal logs, plans, quests and rewards look like thermal receipts:
  - a white slip with a zig-zag torn edge;
  - Space Mono for prices, totals and counters;
  - dashed rules, and "TOTAL" or "ITEM ×1" lines;
  - a "PAID" or "STAMPED" rubber stamp on completion.

  Cards keep the Brutal outline and hard shadow.
- **Night: "Night Market".** It runs from 18:00 to 05:00 Taipei time in Auto mode:
  - deep indigo paper `#17122B` and surface `#231B3D`;
  - lantern colors: neon amber `#FFC531`, neon pink `#FF5FA2` and cyan `#3BE8D0`;
  - light outlines `#F5EBDD`, and hard shadows in a lantern color (no blur, no glow loops).

  Contrast is still ≥ 4.5:1.
- **Setting:** Settings › Appearance offers Auto, Day and Night Market. The choice is stored on the device.
  The switch is instant, with a 200 ms cross-fade (none with reduced motion).

## 8. Planner redesign (front-end only, same Food APIs)

- **Week strip** of 7 day chips. Each chip shows a mini receipt total (`NT$ / kcal`), or "—".
- **Day receipt:** the planned meals as receipt lines (dish, venue, NT$, kcal). The TOTAL line has a
  budget bar, and there is a "PAID" stamp when the day is logged.
- **Build a plan:** a bottom sheet with a budget stepper, mode chips (Balanced, Budget,
  Nutrition, Calories, Survival), diet chips and an optional canteen. The result options are receipts you can swipe through.
  "Save" stamps the day.
- **Nutrition:** four compact meters. Unknown values show as "?", never as 0.
- **Quests:** the "Plan tomorrow" and "Stay within budget" quests show inline with their XP preview.
- **Length:** the phone page fits in about 2 screens (it is about 6 now).

## 9. Work split (local branches; nothing is pushed)

| Agent | Branch | Scope |
|---|---|---|
| Codex (backend) | `agent/progression-backend` | New shared module `backend/app/modules/progression/`, one migration, catalog rarity and colorways, server-side equip lock, notification hooks, pytest, `docs/API.md`, `docs/SCHEMA.md`, handoff |
| Antigravity (tests) | `agent/progression-tests` | Contract tests for section 6, anti-cheat tests (caps, idempotency, verified-only rules), visibility leak tests, later e2e of the section 1 flow |
| Claude Code (leader, front-end) | `agent/progression-frontend` | Theme engine (Day Receipt / Night Market + setting), Planner redesign, progression UI (quests, passport stamps, collection and shop in the Studio, level ring, frames, leaderboard, reward receipt, privacy settings) |

## 10. Acceptance

1. Every reward is computed and granted on the server, and a retry never doubles a reward (tested).
2. Epic and Legendary items can't be unlocked with self-reported logs only (tested).
3. A locked item can't be equipped through any API (tested).
4. The visibility flags hide each field from other users, and calories or spending never appear in public payloads (tested).
5. A new account can go through the section 1 first-session flow on web at 390×844 without errors.
6. Night Market and Day themes both pass contrast ≥ 4.5:1 for text tokens (unit test).
7. `make test` passes.

## 11. Risks

| Risk | Mitigation |
|---|---|
| Moving the freeze puts the 11-24 pitch at risk | Integrate daily into `sprint/2026-11-12`; keep the app runnable at every merge |
| Economy feels grindy or too easy | All numbers in one Python constants module, so tuning needs no migration |
| Codex has about 18% weekly quota left | Contract-first; if Codex stops, Antigravity or Claude continues from the handoff |
| Theme switching needs every screen to read tokens at render time | Theme provider + `useTheme()`; a static `colors` fallback for files not migrated yet |
| People feel pressure to share | Visibility defaults are explicit, and leaderboards stay opt-in |
