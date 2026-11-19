# BRIEF-DEMO-BOTS-01 — Demo bots that react to a real user during the pitch demo

**Owner:** shared (demo tooling). The leader asked for this directly on 2026-11-19: "when someone tries the demo, bots should join in so it feels lively."
**Base:** branch `feature/demo-ready`, after `BRIEF-DEMO-SEED-01`. The demo accounts and `.local/demo-accounts.json` must exist. Do not commit, push or switch branches.

## Design (keep it out of product code)
- Build a **separate local process**, `scripts/demo_bots.py`. It logs in as the demo accounts from `.local/demo-accounts.json` and acts **only through the public local API**, the same way as the seed script.
- The FastAPI app, the database schema and production code stay unchanged. Every rule, rate limit and notification therefore applies to the bots too.
- It runs only when started explicitly: `.venv/bin/python scripts/demo_bots.py`, with Ctrl+C to stop. It refuses any API that is not localhost or a private LAN address.
- **Bots are visibly demo accounts.** The seed already starts their bios with "Demo account ·". Bots never claim to be human in messages.

## Behaviour
The process polls every 3–5 s, with a little random jitter. It reacts **only to non-demo users**, at a believable human pace: random delays of 4–25 s. It must never loop on its own actions.

1. **New post by a real user:**
   - 2–4 bots like it.
   - 1–2 of those bots leave a short comment that fits the post's purpose. Use a template pool for food stories and a short helpful answer for questions, naming a real canteen or dish from `/food/dishes`.
   - On a poll, 2–4 bots vote.
2. **Friend request or follow to a bot:** accept it, or follow back.
3. **Direct message to a bot:**
   - Reply in 3–10 s with a friendly, short message.
   - Use templates, plus a simple food suggestion from `/food/dishes` filtered by any price or keyword in the message.
   - Never more than one reply per incoming message. Stop after 6 replies per conversation per hour.
4. **A real user opens a shared meal table:** 1–2 bots join it within 10–30 s, respecting the seat limit, and post one chat message in the table chat.
5. **A real user joins a bot's open table:** the host bot posts a welcome message in the table chat.
6. **Ambient activity:** every 3–6 minutes one bot makes a new post from the seed photo and caption pool, so the feed moves during a long demo. Off by default with `--no-ambient`. Cap it at 10 posts per run.

**State:** keep the last-seen IDs and timestamps and the replied-message IDs in memory, and also in `.local/demo-bots-state.json`, so a restart does not double-react.

## Acceptance
- With the backend and the bots running, a fresh real account (`tester1`) does each action once: posts, sends a friend request to `demo.linh`, messages her, and opens a table.
  - Within about 30 s it receives the likes, comments, accept, reply and joiners described above.
  - Each reaction appears in the app's notifications.
- No reaction is sent to demo-account actions. Nothing is sent twice after a restart.
- Logs are one line per action, with no tokens or passwords.

## Allowed files
- `scripts/demo_bots.py` (new)
- `scripts/test_demo_bots.py` (new: offline tests for event detection, dedupe and rate caps, using a fake API)
- `docs/RUNNING.md` (append to the "Demo data" section)
- `docs/handoffs/DEMO-BOTS-01.md` (new)

## Reuse
- The HTTP helpers and credential loading from `scripts/seed_demo.py`.
- Request shapes from `apps/client/src/api/client.ts` and `docs/API.md`.
  - Notifications: `/notifications`.
  - Conversations: `/together/conversations`.
  - Tables: `/together/parties`.
  - Feed: `/social/feed`.

## Checks
- `.venv/bin/python -m pytest -q scripts/test_demo_bots.py`
- A live run against the local backend with `tester1`, password `bitetest-2026`, covering the acceptance steps. Paste the bot log lines into the handoff.

## Stop if
- Detecting an event needs an API that does not exist. Report which one; do not query the DB directly.

## Handoff
`docs/handoffs/DEMO-BOTS-01.md`

## Depends on
`BRIEF-DEMO-SEED-01`.
