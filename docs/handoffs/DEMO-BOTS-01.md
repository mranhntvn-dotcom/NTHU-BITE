# DEMO-BOTS-01 handoff

## Files
- `scripts/demo_bots.py` (new), `scripts/test_demo_bots.py` (new), `docs/RUNNING.md` (Demo data paragraph).

## How it works
Separate polling process (3-5 s) using `seed_demo.Api` and the demo credentials. Events: feed (`/social/feed`) as demo.linh for new real-user posts; per-bot `/notifications?after=` for follow/friend_request/message/message_request; `/together/parties` explore + host `/lobby` for tables. Reactions are queued with random delays and de-duplicated via a persisted `seen` set; first start only baselines. No product code or schema changed.

## Checks
- `.venv/bin/python -m pytest -q scripts/test_demo_bots.py` -> 5 passed.
- Live run on the local backend as tester1 (`--no-ambient`). Log (no tokens/passwords):
```
22:08:23 bots: running; Ctrl+C to stop
22:08:35 bots: saw new post 52c9435a (question) from a real user
22:08:44 demo.linh: followed back f4c51c39
22:08:53 demo.minh: liked post 52c9435a
22:08:53 demo.hana: commented on post 52c9435a: Try asking at the canteen counter, the staff know the best picks!
22:08:53 demo.hana: liked post 52c9435a
22:08:58 demo.minh: commented on post 52c9435a: Try asking at the canteen counter, the staff know the best picks!
22:09:35 bots: running; Ctrl+C to stop
22:10:41 bots: saw new post eed94689 (question) from a real user
22:10:49 demo.tom: liked post eed94689
22:10:49 demo.tom: commented on post eed94689: Try [Sandwich Express] Smoked sausage (2 pieces) at Shuimu, 40 NT$.
22:10:49 demo.mei: replied in chat 5854b439: Hi tester1! This is a demo account, happy to talk food. How about [Li Ze Japanese Cuisine] Original Ramen (Soy Sauce) at Shuimu? It is 70 NT$.
22:10:54 demo.yu: liked post eed94689
22:10:54 demo.linh: commented on post eed94689: Try [Bistro] Teppanyaki Noodle with Fried Egg + Milk Tea at Xiao Chi Bu, 65 NT$.
22:11:01 demo.linh: liked post eed94689
22:11:01 demo.minh: liked post eed94689
22:11:36 bots: saw new table 555b63ae from a real user
22:11:43 demo.linh: said in table chat a8e9f6f1: Welcome to the table, tester1! Demo account host here. Glad you joined.
22:11:55 demo.yu: joined table 555b63ae
22:11:59 demo.yu: said in table chat 555b63ae: Hi all, demo account here. Looking forward to lunch!
22:12:27 bots: stopped
22:12:29 bots: running; Ctrl+C to stop
22:12:49 bots: stopped
```
- tester1 notifications after the run: like 6, comment 4, message 2, follow 1. Restart afterwards produced no repeated reactions.

## Not verified / open issues
- Ambient posts (`do_ambient`) and bot votes on a poll were not run live; only the code path exists.
- The friend request to demo.linh gave a follow-back (public account notifies `follow`, not `friend_request`); the `accept` branch for `friend_request` is untested live. The DM test used demo.mei (fresh message request, bot accepted + replied) because tester1's older request to linh was still pending from an earlier probe.
- Only one bot joined the tester1 table (1-2 is random).
- Question comments pick a random dish, not matched to the question text.
- Only demo.linh's feed is polled: a friends-only real post that linh cannot see is ignored.

## Review fix (same task)
- Question comments and DM replies now take the top result of `POST /food/bibi` (prompt = caption / incoming message, as the bot, 20 s timeout, no retry), cached per text so one post is one Bibi call. Fallback: the old random/price-keyword pick when Bibi errors (e.g. its 6/min limit) or returns nothing.
- Wording: suggestion templates vary; "demo account" appears only in the first reply of a conversation and in the host's table welcome, not in joiner chat lines.
- Test: `test_bibi_pick_cached_and_fallback` added; `pytest -q scripts/test_demo_bots.py` -> 6 passed.
- Live check as tester1, post "Any spicy noodles under 100 NT$?":
```
22:14:01 bots: saw new post 9cec0a09 (question) from a real user
22:14:32 demo.minh: commented on post 9cec0a09: [Zhen Yu Pin Congee & Noodle] Beef Pot-au-feu Noodle Soup at Fengyun (90 NT$) should fit.
```
  Matches noodles and the 100 NT$ budget; Bibi cannot verify "spicy" (documented warning), so the dish is not necessarily spicy. Only one comment appeared in the 40 s window (1-2 random).
- Bots stopped after the check.
