# SHARED-BRUTAL-UI-PHASE3 Handoff — Discover hero and Profile bento

**Owner:** leader (direct request, no Issue number)
**AI agent used:** Claude Code (leader/front-end role in the three-agent sprint, see `DECISIONS.md` 2026-11-12)
**Branch:** `agent/brutal-phase3` (from `sprint/2026-11-12`); local only, not pushed
**Date:** 2026-11-12
**Status:** Ready for review. The Food owner should review the Discover changes because Discover is a Food screen.

## Summary

Part of phase 3 of [SHARED-BRUTAL-UI](../features/SHARED-BRUTAL-UI.md), done on the shared screens:
- **Discover hero:** an amber slab with a 6 px hard shadow and an ink sticker tag. On desktop,
  three tilted dish stickers (noodles, rice, bao) replace the dumpling photo, and an NTHU
  stamp is added. The speech bubbles are outlined.
- **Discover filters:** category filters now use `BiteChip`, and the filter panel is a brutal slab.
  The filter behavior is unchanged.
- **Profile layout (bento grid):** follows the "4 · Profile (bento grid)" board in the BITE Style Lab. The order is:
  - an identity row (photo, name, handle) and the bio;
  - a mint avatar tile with the 3D character and a Customize button;
  - Streak and Meals logged tiles;
  - Following, Followers and Likes;
  - a Calories-this-week bar chart with a dashed line at the daily average;
  - Spent this week and Top table buddy;
  - Most eaten;
  - then the tabs.

  Phones stack the tiles in 2 columns. Desktop puts the avatar tile beside the stat column.
  Every number comes from an existing API: `/club/stats` (week and month), `/together/streaks`, `/club/meals`
  and `/social` totals. The design's "Under budget" tile and its 2,000 kcal goal have no stored data, so
  they became "Spent this week" (logged spend, or a menu-price estimate labeled "est.") and the weekly
  average line. Owner-only tiles are hidden in "Preview my profile". Days with meals that have no
  calorie data show "?" and are never shown as zero.
- **`BiteChip`:** `hitSlop` of 4 px top and bottom, so the touch target is 48 px while the pill stays 40 px.

## Changed files

| Path | Change |
|---|---|
| `apps/client/src/components/ClubHero.tsx` | Brutal hero; the testIDs `club-hero-copy/buddy/photo` are kept for `e2e/club.mjs` |
| `apps/client/app/(tabs)/index.tsx` | Category `BiteChip`s; slab filter panel |
| `apps/client/src/profile/ProfileBento.tsx` (new) | Bento tiles: social totals, avatar, streak, meals, week calories, spend, buddy, most eaten, achievements |
| `apps/client/app/(tabs)/profile.tsx` | Hero rebuilt as identity + bento grid; 3 more read-only resources (month stats, streaks, meal log). The testIDs `profile-hero`, `profile-identity`, `profile-character-panel`, `profile-social-totals`, `profile-bio` and `profile-achievements` are kept |
| `apps/client/src/components/ui.tsx` | `BiteChip` hitSlop |

No API, schema, token or navigation change.

## Actual tests and results

- `npx tsc --noEmit`: passed. `npm test`: 103 passed, 0 failed.
- ESLint on the touched files: 0 errors and 1 warning (`react-hooks/set-state-in-effect` in Discover); the warning was there before this change.
- Manual web check with Chromium at 390×844 and 1280×860, on a disposable database with
  `docs/data/demo-catalog.json` and a synthetic account. Discover and Profile were checked, and there were no page errors.
  Screenshots: `.cache/brutal-ui-phase3/`.
- After all branches were merged into `sprint/2026-11-12`, `make test` passed: backend 519, scripts 54 (3 skipped), client 114, ESLint 0 errors.
- Not run: native iOS/Android, and the Playwright e2e suites (`e2e/profile-banner.mjs` and `e2e/table-profile-acceptance.mjs` check Profile).

## Known problems and follow-up

- Metro on the NTFS drive often serves a stale bundle. Stop the old process by PID (it shows as
  `MainThread`), then run `expo start --clear`.
- On the stamp, `colors.error` is used instead of `tomato`, because tomato text on paper is below 4.5:1.
- Still to do in phase 3: Social feed (Social owner) and the Table/Passport sticker zine (Together owner).
- Merge order: merge `sprint/2026-11-12` after `feature/brutal-ui`. Conflicts are expected with
  `origin/feature/SOCIAL-feed-enhancements` in `ui.tsx` (see the phase 1 handoff).

## Security and privacy

No network use at runtime, no new dependency. The preview database and account were disposable and kept in the scratchpad.
