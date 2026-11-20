
## LIVE-01

Files: `apps/client/src/table/{TableDetails.tsx,LobbyStage.tsx,joinDiff.ts}`, `apps/client/tests/join-diff.test.mjs`, `apps/client/app/(tabs)/social.tsx` (timer + pill only), `apps/client/src/tutorial/TipBubble.tsx` (width only).

- Lobby: details + lobby refetch every 3 s while the table is open, screen focused and `AppState` active; both `retainData`. Lobby object is memoised on its JSON so identical polls do not rebuild the 3D scene (no stop condition hit).
- Join: `newMemberIds` (pure) diffs seated user ids; first load never counts. Toast "<name> joined the table", seat row highlighted 2 s, `LobbyStage` `Pop` wrapper scales 0 to 1 with overshoot in 400 ms for members not seated when the stage opened (skipped under reduced motion). Own join is not announced.
- Feed: every 10 s (focused + active) refetches the same pages into a separate `live` state; shown cards only take fresher counts, order is untouched. Posts newer than the shown set raise the pill "N new posts · tap to show" (merged with the existing 45 s pulse pill).
- Tablet: TipBubble drops `maxWidth: 420` at 700-899 px.
- Discover filter row (`index.tsx`) NOT changed: below 1040 px it already renders the single scrollable chip line with "Filters · Sort" at the end, so 700-899 px should already match phones. If the wrapped row was seen on a real tablet it was likely at 900-1039 or a wider CSS width; needs lead's device check and a decision (brief says nothing changes at >=900).

Checks: `npx tsc --noEmit` pass (no output); eslint on the listed paths 0 errors, warnings only (new react-hooks warnings: setState-in-effect in TableDetails/social, ref read in LobbyStage; same patterns exist elsewhere); `npm test` 151 pass, 0 fail.
Not run: any device/browser check, Pop animation visually, dev servers.

## DB-01

Files: `scripts/pitch.sh` (new), `scripts/seed_demo.py`, `scripts/demo_bots.py`, `scripts/test_seed_demo.py`, `scripts/test_demo_bots.py`, `docs/RUNNING.md` (Demo data).

- `pitch.sh reset|start|seed`: sets `DATABASE_URL=sqlite:///.../backend/data/pitch.db`, `MEDIA_DIRECTORY=backend/data/private_media/pitch`, `DEMO_BOTS_STATE=.local/pitch-bots-state.json`. `reset` runs alembic + imports the 3 real catalogs into pitch.db only (fresh DB has no menus otherwise). Nutrition/dish-art extras present in the dev DB are not copied.
- Seed: 12 accounts, 30 posts (oldest first; API stamps "now" so timestamps cannot be backdated, only list order is shaped), @mention replies (no parent-comment API), polls with uneven votes, 5 tables (one with 1 seat left of 3, one of 4; spicy-noodle table bot-hosted and open), 5 direct chats + 2 group chats. Api retry now waits out the 10/min login limit (first seed run takes minutes).
- Bots: new real users found by username-prefix `/social/search` (a-z0-9, every 4 s, no new endpoint); 2 bots DM + 1 follows, 15-40 s, once per user persisted. Ambient table every 3-5 min (first ~25 s after start), 30-90 min ahead, else nearest valid slot (slots exist only 11:00-13:30 and 17:00-20:00); cap 3 of the bots' own open tables (seeded ones do not count), 8 per persisted run; 2-3 bots join one by one. Ambient posts use 15 separate captions (persisted, no repeats). `--no-ambient` still disables posts/tables, not greeting.
- Tests: `.venv/bin/python -m pytest -q scripts/test_seed_demo.py scripts/test_demo_bots.py` 30 passed.
- Live on pitch.db (probe account `probe7f42c7`, registered t=0): detected at once; follow arrived ~32 s (bot log 00:14:09), 2 message requests ~39 s (00:14:16); own table created t=45.9 s, first bot join 9.2 s later; seed summary 12 accounts / 30 posts / 5 tables / 27 messages. Ambient table after the cap fix: opened 00:21:06 (bots started 00:20:39), joins at 00:21:30 and 00:21:41. An earlier run had no ambient table because seeded tables counted against the cap; fixed and re-run.
- `bite.db` mtime unchanged (1795190429 before and after). All servers/bots stopped, ports 8000/8081 free.
- Not run: seed re-run for idempotency on a populated pitch.db; group chats visually; Expo web UI; ambient post in the second bot run (first run posted one at 00:18:24). Backend ran from `pitch.sh start` (Expo also launched).
- Risk: `.local/demo-accounts.json` passwords are shared with the dev DB seed; the pitch DB uses the same accounts. Leftover probe account and test tables remain in pitch.db until the next `reset`; run `reset` + `seed` before the pitch.

### LIVE-01 follow-up (lead live check)
- Hero card and list tickets now refresh: `TableDetails` takes optional `onCountChange`, fired when the 3 s poll sees `member_count` change (not on first load); `src/components/TableLobby.tsx` passes `bump` (revision +1). Note: the wiring lives in `TableLobby.tsx`, not `app/(tabs)/together.tsx` (which only renders `TableLobby`); `together.tsx` untouched.
- Desktop Discover filter row (`app/(tabs)/index.tsx`, desktop branch only): chip group is now a horizontal `ScrollView` (`flex: 1, minWidth: 0`) and "Filters · Sort" stays at the right on the same row; no wrapping.
- Checks: tsc pass; eslint 0 errors; npm test all pass. Not run: visual check at 1280 px.
