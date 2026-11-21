# BRIEF-PITCH-DB-01 — A clean pitch database with a lively campus

**Task:** PITCH (leader request 2026-11-21). Branch `feature/demo-polish`. **Owner:** Sonnet implementer. Script and docs only; no product code.

## Goal
On 24/11 the team starts the app on a **separate, clean pitch database**. The tester then sees:
- a Feed full of believable, fun content;
- open tables that bots create and fill;
- Chat with bot conversations;
- fast bot reactions to everything the tester does.

The developers' own `backend/data/bite.db` must stay untouched.

## Acceptance
1. **Separate DB, one command.**
   - Find how the backend picks its DB (`backend/app/core/config.py:7` `database_url`, env override) and how `make dev` and the migrations/bootstrap create a fresh schema.
   - Provide `scripts/pitch.sh` (bash) that:
     - with `reset`, deletes and recreates `backend/data/pitch.db` (refuse any other path);
     - with `start`, runs backend + web against `pitch.db` (`DATABASE_URL=sqlite:///./data/pitch.db` or the existing env name);
     - with `seed`, runs `demo_photos.py` if photos are missing, then `seed_demo.py`, waits 70 s (auth limit), then starts `demo_bots.py --no-ambient=false` style live mode.
   - Document the 3 commands in `docs/RUNNING.md` § Demo data.
   - `bite.db` is never opened by these commands.
2. **Richer seed** (`scripts/seed_demo.py`)
   - **Accounts:** 12 demo accounts (8 existing + 4 new, same "Demo account ·" bio rule, varied avatars).
   - **Feed:** about 30 posts over the past 3 days:
     - photo meal blogs with verdicts;
     - funny/relatable questions ("Is the 12:05 queue at Fengyun a scam?", "Best food to survive midterms?");
     - polls with uneven votes;
     - comments that reply to each other.
     - Timestamps must look natural. If the API stamps "now", keep the order sensible and note the limit.
   - **Tables:** 4–5 tables at different near-future slots and canteens. Some are 1 seat from full; one is hosted by a bot and joinable.
   - **Chats:** the existing bot-to-bot chats, plus 2 group-ish conversations if the API supports them.
   - Still idempotent and API-only.
3. **Bots, pitch mode** (`scripts/demo_bots.py`)
   - **New real user:** when a new real account appears (first seen in a feed, notification or lobby, or detected by polling a lightweight endpoint you find), within **15–40 s**:
     - 2 bots send a friendly message request ("Hey! New on BITE? Ask me where to eat");
     - one bot follows them.
     - Each bot does this once per user, persisted.
   - **Ambient tables:** every 3–5 min a bot opens a new public table 30–90 min ahead at a valid slot. Other bots join it one by one over the next 20–60 s, so the explore list visibly fills. Cap: at most 3 bot-hosted open tables at once.
   - **Real user's table:** the first bot join stays within ~10 s (already measured 9 s; keep it).
   - **Ambient posts:** keep them (≤10 per run), but **never repost a seed caption under another author**. Use a separate list of ~15 fresh captions with photos.
   - Everything stays capped, persisted and restart-safe, as in BRIEF-DEMO-POLISH-02.
4. **Cleanup helper:** `scripts/pitch.sh reset` is the cleanup. Do not delete rows from `bite.db`.

## Allowed files
- `scripts/pitch.sh` (new)
- `scripts/seed_demo.py`, `scripts/demo_bots.py`, `scripts/test_seed_demo.py`, `scripts/test_demo_bots.py`
- `docs/RUNNING.md` (Demo data section)
- `docs/handoffs/PITCH.md` (section "DB-01"; create the file if LIVE-01 has not yet)

## Checks
- `.venv/bin/python -m pytest -q scripts/test_seed_demo.py scripts/test_demo_bots.py`
- Live, on the pitch DB only:
  1. `scripts/pitch.sh reset && scripts/pitch.sh start`, then `seed`.
  2. With a fresh throwaway account, via the API: register, confirm 2 message requests and a follow arrive within 40 s, create a table and time the first bot join, wait for one ambient table and its joins.
  3. Paste timestamps into the handoff. Stop everything afterwards.
  4. Confirm `bite.db`'s mtime did not change.

## Stop if
- The schema bootstrap cannot create a fresh DB without the dev DB.
- Detecting new real users needs a new API endpoint.

## Handoff
`docs/handoffs/PITCH.md` § DB-01. **Depends on:** none (LIVE-01 touches no shared files).
