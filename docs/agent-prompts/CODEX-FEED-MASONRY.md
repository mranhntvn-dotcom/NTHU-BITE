# CODEX-FEED-MASONRY — Feed cards pack into two columns without holes

**Owner:** Codex. Leader request 2026-11-20. **Branch:** `feature/feed-masonry` (worktree given to you). Do not commit, push or merge.

## Problem
On desktop (width ≥ 900) the Feed renders posts in a `flexDirection: 'row', flexWrap: 'wrap'` container with each card at `48.5%` width (`apps/client/app/(tabs)/social.tsx:125-133`). Each row is as tall as its tallest card, so a short question card next to a long photo meal blog leaves a big empty hole under the short card. The page looks uneven.

## Goal / Acceptance
- Desktop: two independent columns (masonry). Each new post goes into the column that is currently shorter, so short and long cards pack tightly. Use measured heights (`onLayout`) with a simple estimate (photo blog > poll > question) before measurement; no new dependency.
- Reading order stays newest first, roughly left-to-right then down. A card must never jump columns after it has been measured unless the feed list changes (no flicker on like/comment updates — `overrides` changes must not reshuffle).
- "Load more posts" appends to the existing columns without reshuffling cards already shown.
- Mobile/narrow (< 900): unchanged single column.
- Cards keep their current style, `MotionView` animation, `PostCard` props and keys.
- No API, type, or shared component change.

## Allowed files
- `apps/client/app/(tabs)/social.tsx`
- `apps/client/src/feed/masonry.ts` (new, optional: the pure column-assignment function)
- `apps/client/tests/feed-masonry.test.mjs` (new, optional: tests for that pure function, same style as other `tests/*.test.mjs`)
- `docs/handoffs/FEED-MASONRY.md` (new)

## Checks
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint "app/(tabs)/social.tsx" src/feed`
- `cd apps/client && npm test` (avatar tests need `PATH=<repo>/.venv/bin:$PATH`; if Python deps are missing, report it instead of skipping silently)
- Visual check if you can run the app (`make dev` from the repo root, web at http://localhost:8081, sign in, open Feed at 1440×900). If you cannot run it, say so in the handoff.

## Stop if
- The fix needs changes to `PostCard`, `MotionView` or shared layout tokens.
- Feed paging state makes stable columns impossible without a refactor of `useResource`.

## Handoff
`docs/handoffs/FEED-MASONRY.md`: what changed, checks actually run with results, what was not verified.
