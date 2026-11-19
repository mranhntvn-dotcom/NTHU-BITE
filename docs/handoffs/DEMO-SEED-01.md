# DEMO-SEED-01 handoff

## Files
- `scripts/demo_photos.py`, `scripts/seed_demo.py`, `scripts/test_seed_demo.py` (new)
- `docs/RUNNING.md` ("Demo data" section)

## Checks
- `.venv/bin/python -m pytest -q scripts/test_seed_demo.py`: 17 passed.
- Seed run 1 (live local backend): accounts 8, avatars 8, profile_photos 8, posts 16, likes 66, comments 20, votes 14, messages 13, tables 2.
- Seed run 2: all zero new, reused 8 (idempotent).
- Feed as `demo.minh`: 16 demo posts, 66 likes, 20 comments; explore lists "Lunch at Fengyun, join us!".

## Notes / open issues
- Wikimedia rate-limited downloads (HTTP 429) after 13 photos, even with backoff; 13 photos are in use (cycled), not 24. Re-run `demo_photos.py` later for more.
- `backend/data/demo-photos/` is NOT ignored by the current `.gitignore` (only `backend/data/private_media/` is); `.gitignore` was outside the allowed files.
- All-to-all follows make every pair friends (friend = mutual follows), so no friend requests are sent.
- Table times are chosen relative to "now"; each table is skipped on re-run if an open one with the same title exists. If no slot is left today, tomorrow is used.
- One stray test meal (client_key `demo-zzzzzzz`) was logged for `demo.linh` while probing and deleted via the API.
- Not verified: visual look of avatars in the app; the second table's join by a newcomer in the UI.
