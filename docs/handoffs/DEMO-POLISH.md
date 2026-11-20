# DEMO-POLISH handoff

## 01 — Questions and polls default to Community
- Files: `apps/client/src/components/PostComposer.tsx` (`defaultAudience`, `audienceTouched`), `apps/client/src/components/PostCard.tsx` (comment pluralisation).
- Checks: `npx tsc --noEmit` pass; eslint on both files pass; `npm test` 144/144 pass.
- Not run: manual browser/device check.
- Open issues: none.

## 02 — Demo bots: on-topic answers, faster and livelier tables
- Files: `scripts/demo_bots.py`, `scripts/test_demo_bots.py`.
- Answers: new shared `find_dish` (Bibi, then `parse_request` keyword/price search, else None) used by `answer_text` and `reply_text`. Empty -> neutral "Try asking at the canteen counter..." line; no random dish. A DM text with trigger words but no keyword/price now gets chatter instead of a random dish.
- Speed: cause was ordering. Table reactions waited behind feed + 8 notification calls, a 3-5 s sleep, and Bibi calls (20 s timeout) inside `run_due`. Now: tables and table chats first, then `run_due`, then feed/notifications, loop sleep 1-2 s, Bibi timeout 8 s, join delay 4-12 s (was 10-30), welcome 2-5 s. A poll still takes ~5 s when a Bibi call runs; a log line `slow poll` appears if a poll exceeds 2 s.
- Livelier: after the welcome, another seated demo member says a hello 3-8 s later (`do_welcome`). Real messages in a table chat with demo members get one reply (`poll_table_chats`, watermark `state["tw"]`, tables tracked in `state["tables"]`, max 6), 2-5 s delay, cap 4 per chat per 10 min, bot messages ignored, first sight only baselines.
- Bug found and fixed: the table-say `client_key` used `text[:12]`, so a second welcome from the same host at the same table got HTTP 409 (seen live); the key now uses the full text.
- Live (local backend, throwaway account `polish.tester`), before -> after:
  - Join table: welcome ~25 s (lead's dry run) -> 7 s; hello 5 s after that (23:18:49 join, 23:18:56 welcome, 23:19:01 hello).
  - New table: first bot join ~10-30 s -> 9 s (23:22:54 saw, 23:23:03 joined; 2nd join 23:23:04, line 23:23:08).
  - Table chat "what should I order?": reply 8 s with Bibi suggestion (23:22:33 -> 23:22:41), "...curry under 90 NT$" gave a curry dish at 85 NT$. First run, a no-keyword text got chatter at 14 s (Bibi empty + slow poll).
  - Public question "Where can I get cheap curry rice for lunch?": 23:19:59 posted, 23:20:12 "Try [Li Ze Japanese Cuisine] Curry donburi at Shuimu, 60 NT$." (on topic).
- Checks: `.venv/bin/python -m pytest -q scripts/test_demo_bots.py scripts/test_seed_demo.py` -> 25 passed (new: keyword/neutral answer test, table welcome + hello + chat reply cap/no-repeat/restart test).
- Not run: ambient posts live; join-timing was measured once per case, not statistically. The join-delay and chat-reply delay were shortened after the first live run; the second run confirmed table join and chat reply only. Backend and bots stopped; `.local/demo-bots-state.json` restored from before the test. The `polish.tester` account remains in the local DB.
- Open issues: `docs/RUNNING.md` not changed (text already covers joining and welcoming; table-chat replies not mentioned).
- Follow-up: `docs/RUNNING.md` demo-bots paragraph now mentions table-chat replies (1 per real message, max 4 per chat per 10 min), the second-member hello, and the 70 s wait after `seed_demo.py`.
