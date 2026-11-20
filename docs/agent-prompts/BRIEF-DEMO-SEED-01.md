# BRIEF-DEMO-SEED-01 — Lively demo accounts with posts, interactions, photos and varied 3D avatars

**Owner:** shared (demo tooling). Direct leader request 2026-11-19: "create ready-made accounts that post and interact, with demo photos from the web and different 3D avatars", for the 24/11 first pitch.
**Base:** branch `feature/demo-ready`. Do not commit, push or switch branches.

## Goal
`scripts/seed_demo.py` fills the **local** database with a believable small campus community. It works only through the running local API (`http://127.0.0.1:8000/api/v1`, `--api` to override), so every rule, validation and notification applies. The script is **idempotent**: a re-run reuses existing accounts and does not duplicate posts, comments or likes.

## Acceptance
1. **Eight demo accounts**, each marked as a demo account in a visible way:
   - Usernames: `demo.linh`, `demo.minh`, `demo.an`, `demo.mei`, `demo.kai`, `demo.yu`, `demo.hana`, `demo.tom`, or similar friendly names.
   - Display names are plausible student names.
   - Each bio **starts with "Demo account ·"** followed by a short food-loving bio in English.
   - Passwords are random, generated once and saved to `.local/demo-accounts.json`. That path is git-ignored; follow `scripts/create_test_account.py` for this pattern. Never print passwords.
2. **Profile photo:** each account has one, taken from the downloaded photo set; food or abstract images are fine, no real faces.
3. **3D avatars** saved with `PUT /club/avatar`:
   - Every account looks different: body type (mix boy and girl), skin tone, face, hair style and colour, eyes, and clothing from the **base** catalog. Optionally use hex colours.
   - At most one account may use the Black Swordsman preset and at most one the Lightning Knight preset.
   - Never use retired entries (`retired: true` in `/club/wardrobe`).
4. **Feed content:**
   - About 16 posts spread across the accounts, mixing the three `purpose` types: food-story posts with a photo (`blog`), questions and polls. Use the payload shapes the client sends; read `apps/client/src/api/client.ts` and `docs/API.md`.
   - Captions are short and natural English about the real canteens and dishes in the catalog (`GET /food/dishes`, `/food/canteens`). Tag `dish_id`/`canteen_id` where the API allows.
   - Photo posts go through the real capture flow (`POST /capture/tickets`, then the post with `image_base64`). Resize photos to ≤ 1280 px JPEG before upload.
5. **Interactions:**
   - Follows and friendships between most demo accounts.
   - Every post gets 2–6 likes and 0–3 comments from other demo accounts, with poll votes on polls.
   - A couple of direct-chat conversations between demo accounts, each with 3–5 messages.
6. **Tables:** 2 open shared meal tables for later today, at real canteens, hosted by demo accounts. Each has 1 extra member and free seats, so a newcomer can join right away. They are created via the parties API.
7. **Meals:** a few logged meals per account, so Profile stats are not empty.
8. **Photos from the web, licence-safe only:**
   - `scripts/demo_photos.py` downloads about 24 food photos from **Wikimedia Commons** through its public API.
   - Search for Taiwanese and Asian dishes, for example "beef noodle soup", "lu rou fan", "bubble tea", "dumplings" or "bento".
   - Accept only files whose `extmetadata.LicenseShortName` is CC0, Public domain, CC BY or CC BY-SA.
   - Save them to `backend/data/demo-photos/`, which is git-ignored with the rest of `backend/data`.
   - Write `backend/data/demo-photos/CREDITS.md`: file name, title, author, licence and source URL for every image.
   - Send a descriptive User-Agent with a generic project name and no personal email.
   - If the network is unavailable, fall back to generating simple coloured placeholder images with Pillow, and say so.
9. **Command:** `.venv/bin/python scripts/seed_demo.py` (backend running) prints a short summary: accounts, posts, likes, comments, tables.

## Allowed files
- `scripts/seed_demo.py` (new)
- `scripts/demo_photos.py` (new)
- `scripts/test_seed_demo.py` (new; offline unit tests for the pure helpers: licence filter, idempotency keys, avatar variety)
- `docs/RUNNING.md` (a short "Demo data" section)
- `docs/handoffs/DEMO-SEED-01.md` (new)

## Reuse
- `scripts/create_test_account.py`: HTTP helpers, local-only URL check, credential file pattern.
- `apps/client/src/api/client.ts`: exact request shapes for posts, capture tickets, likes, comments, votes, follows, chat, parties, avatar and profile photo.
- `docs/API.md`.

## Checks
- `.venv/bin/python -m pytest -q scripts/test_seed_demo.py`
- Run the seed twice against the local backend (it is running on :8000 with the leader's real local DB). The second run creates nothing new.
- `curl` `/social/feed` with a demo account and confirm the posts and counts.

## Stop if
- An API needed for a step does not exist. Report it and skip that step; do not write to the DB directly.
- Wikimedia returns nothing usable.

## Handoff
`docs/handoffs/DEMO-SEED-01.md`

## Depends on
None.
