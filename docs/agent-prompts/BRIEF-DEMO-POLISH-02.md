# BRIEF-DEMO-POLISH-02 — Demo bots: on-topic answers, faster and livelier tables

**Task:** DEMO-POLISH (leader request 2026-11-20). Branch `feature/demo-polish`. Script-only change; no product code.

## What the dry run showed (2026-11-20, 22:53–23:01, log in the lead's scratchpad)
1. Question "Where can I get cheap curry rice for lunch?" got the bot comment "I would go for [Sandwich Express] Poached egg at Shuimu, 15 NT$." `/food/bibi` answers that prompt with curry dishes (60–85 NT$) when called directly, but for natural prompts Bibi can also return **0 dishes** (e.g. "Any warm soup for a cold night?" → query "warm cold night", total 0). `answer_text` then falls back to a **random** dish.
2. Joining a demo table: the host's welcome arrived about 25 s after "Confirm join". Only the host spoke; nothing else happened at the table.

## Acceptance
- **Question comments are on topic.** When Bibi gives nothing, `answer_text` uses the same keyword/price search as `reply_text` (`parse_request` + `/food/dishes?q=…&max_price_twd=…`). Only when that is empty too, use the neutral "Try asking at the canteen counter…" line. Never a random unrelated dish. Extract one shared helper used by both paths.
- **Faster table reactions.** A real user joining a demo-hosted table gets the host welcome within **~10 s** of joining (measure it live). A real user's new table gets its first bot join within **~15 s**. Keep a short random delay so it does not look instant (welcome 2–5 s, join 4–12 s).
  - Find where the time goes first (the poll loop makes ~12+ HTTP calls per tick, and Bibi calls run synchronously with a 20 s timeout inside `run_due`). Fix the cause, e.g. check tables before the 8 notification calls, avoid blocking the loop on Bibi longer than needed, or poll notifications less often than tables. Report the before/after timings.
- **Livelier tables** (all through the public API, all capped so a demo never floods):
  - After the host welcome, **1 other seated demo member** says a short hello 3–8 s later (if one is seated).
  - When a real user **writes in a table chat** that has demo members, one demo member replies within ~5–10 s. A food question gets a suggestion via the shared helper; other text gets a short friendly line. Cap: at most 1 bot reply per real message and **4 bot replies per table chat per 10 min**.
  - When bots join a real user's table, the first joiner also says one line (existing `JOIN_LINES` behaviour) — keep it.
- Messages never claim to be human; keep "demo account" in the host welcome as today.
- Restart safety stays: every new reaction goes through `first(...)`/persisted state so a restart never repeats it; first start still only baselines.
- `--no-ambient` and all existing behaviour keep working.

## Allowed files
- `scripts/demo_bots.py`
- `scripts/test_demo_bots.py`
- `docs/RUNNING.md` (only the demo-bots paragraph, if behaviour text changes)
- `docs/handoffs/DEMO-POLISH.md` (your section "02" only)

## Reuse
- `parse_request` `scripts/demo_bots.py:47`; `reply_text` (keyword search) and `answer_text`, `bibi_pick` in the same file.
- Table polling `poll_tables` (~line 273), `do_table_say`, `WELCOME`, `JOIN_LINES`, `plan()` (~line 98), `first()`.
- Table chat messages: `GET /together/conversations/{cid}/messages` (already used in `do_dm`); the party payload has `conversation_id` (see `do_table_say`). Message items have `id`, `sender_id`, `sender_name`, `kind`, `text`.
- Fake API pattern in `scripts/test_demo_bots.py`.

## Steps
1. Read `scripts/demo_bots.py`, `scripts/test_demo_bots.py`, `docs/handoffs/DEMO-BOTS-01.md`.
2. Shared suggestion helper; switch `answer_text` to it. Unit test: Bibi empty → keyword hit used; keyword empty → neutral line; never random.
3. Measure a poll tick (add a timing log line behind a `--verbose` flag or just measure in a test run), then restructure for speed.
4. Second-member hello + table-chat replies with caps and persisted watermarks per table chat. Unit tests for: one reply per real message, cap of 4 per 10 min, no reply to bot messages, restart does not repeat.
5. Live check against the local backend (see Checks), then the handoff.

## Checks
- `.venv/bin/python -m pytest -q scripts/test_demo_bots.py scripts/test_seed_demo.py`
- Live (local only): `make dev`, wait for health, `.venv/bin/python scripts/seed_demo.py`, **wait 70 s** (auth limit is 10 logins/IP/min), `.venv/bin/python -u scripts/demo_bots.py --no-ambient`. Use a throwaway real account via the API (register once; reuse it on reruns) to: join a demo table, write "what should I order?" in its chat, open a new table, post a public question "Where can I get cheap curry rice for lunch?". Paste the bot log lines with timestamps into the handoff. Stop the backend and bots afterwards.

## Stop if
- A needed endpoint does not exist or needs a product/API change.
- Speed needs threads/async beyond a small, well-contained change — report the measurements and a proposal instead.

## Handoff
`docs/handoffs/DEMO-POLISH.md`, section "02". **Depends on:** none (no shared files with 01).
