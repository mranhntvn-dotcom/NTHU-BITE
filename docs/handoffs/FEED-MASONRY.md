# FEED-MASONRY handoff

**Owner** Codex, by direct leader assignment  
**Branch** `feature/feed-masonry`  
**Date** 2026-11-20  
**Status** Ready for review with browser verification pending  
**Scope** Social UI against `origin/main` (`f4c243d`). The [task brief](../agent-prompts/CODEX-FEED-MASONRY.md) authorizes the helper, test, and handoff paths that the ownership map classifies as shared.

## Summary

At 900 px and above, the Feed packs posts into two independent stacks. It assigns cards in server order, starting on the left and putting each new card into the shorter column. A caption-length adjustment supplements the photo, poll, and text estimates until the card has a measured height.

The layout preserves column assignments when the next response starts with the same ordered post IDs, including same-ID refreshes and appended pages. Card interactions update the rendered post and its stored height for future placement. A response that replaces, removes, or reorders the original prefix can repack the columns. Below 900 px, the Feed still uses the original single-column layout.

## Changed files

- `apps/client/app/(tabs)/social.tsx` renders and measures the desktop columns and reuses the existing card styles, animation variant, keys, and handlers.
- `apps/client/src/feed/masonry.ts` assigns posts to columns using known heights, estimates, and the existing card gap.
- `apps/client/tests/feed-masonry.test.mjs` covers initial placement, same-ID updates, measured placement on append, and repacking after the feed changes.
- `docs/handoffs/FEED-MASONRY.md` records the implementation and verification.

## API, schema, and privacy

This is a client layout change with zero new dependencies or migrations. Existing API contracts, shared components, and server-side post and photo visibility rules apply.

## Checks run

- `npx tsc --noEmit` passed.
- `npx eslint "app/(tabs)/social.tsx" src/feed` exited successfully with zero errors and three warnings reproduced on the baseline. The warnings cover an unused router and two state-setting effects.
- `npm test` passed 25 of 26 test files, including both Python-backed avatar test files. The worktree has no local venv, so PATH included the existing project venv. The failing file was `tests/api.test.mjs`.
- `node --test --test-isolation=none tests/*.test.mjs` passed 147 of 148 tests, including all four masonry cases. The sole failure was “real localhost HTTP round trip sends login JSON and authenticated filters,” which received `listen EPERM` on `127.0.0.1`.
- The Social scope gate flagged the task-approved shared files and the pre-existing untracked task brief. The working-tree review confirmed that edits are limited to the four allowed output paths.
- Browser and device verification were not run. The sandbox denied a loopback socket before `make dev`, so no development servers were started. The Python backend suite was outside this client-only change.

## Review notes

At 1440×900, confirm a short question stacks under another card while a tall photo receipt occupies the other column. Like a post, return from its comments, and load another page to verify that displayed cards keep their columns. Check the single-column layout below 900 px. The first page uses estimates, so its visual reading order is approximate when actual heights differ. Keyboard and assistive-technology traversal follows each column's card order.

Measurements are collected on the outer card wrapper and placement updates before a new feed list is painted. [React Native layout events](https://reactnative.dev/docs/view#onlayout) and [React state adjustment when inputs change](https://react.dev/reference/react/useState#storing-information-from-previous-renders).

## PR description

**Pack desktop Feed cards into two independent columns**

Use measured card heights to place additional Feed posts while preserving existing column assignments on same-ID updates and page appends. Include regression coverage for mixed card heights and feed changes. Typecheck and lint complete. The sandbox blocks the localhost API test and browser smoke check.
