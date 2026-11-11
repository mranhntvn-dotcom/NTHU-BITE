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
- **Profile bento:** Following, Followers and Likes are colored bento tiles. On phones they sit
  in a full-width row under the hero. The "Only you" achievements show Level, Club points and badges as tiles.
- **`BiteChip`:** `hitSlop` of 4 px top and bottom, so the touch target is 48 px while the pill stays 40 px.

## Changed files

| Path | Change |
|---|---|
| `apps/client/src/components/ClubHero.tsx` | Brutal hero; the testIDs `club-hero-copy/buddy/photo` are kept for `e2e/club.mjs` |
| `apps/client/app/(tabs)/index.tsx` | Category `BiteChip`s; slab filter panel |
| `apps/client/src/profile/ProfileBento.tsx` (new) | `BentoTile`, `BentoRow`, `SocialTotalsBento`, `AchievementsBento` |
| `apps/client/app/(tabs)/profile.tsx` | Uses the bento components; the testIDs `profile-social-totals` and `profile-achievements` are kept |
| `apps/client/src/components/ui.tsx` | `BiteChip` hitSlop |

No API, schema, token or navigation change.

## Actual tests and results

- `npx tsc --noEmit`: passed. `npm test`: 103 passed, 0 failed.
- ESLint on the touched files: 0 errors and 1 warning (`react-hooks/set-state-in-effect` in Discover); the warning was there before this change.
- Manual web check with Chromium at 390×844 and 1280×860, on a disposable database with
  `docs/data/demo-catalog.json` and a synthetic account. Discover and Profile were checked, and there were no page errors.
  Screenshots: `.cache/brutal-ui-phase3/`.
- Not run: native iOS/Android, `e2e/club.mjs`, full `make test`. Antigravity runs `make test` for the sprint.

## Known problems and follow-up

- Metro on the NTFS drive often serves a stale bundle. Stop the old process by PID (it shows as
  `MainThread`), then run `expo start --clear`.
- On the stamp, `colors.error` is used instead of `tomato`, because tomato text on paper is below 4.5:1.
- Still to do in phase 3: Social feed (Social owner) and the Table/Passport sticker zine (Together owner).
- Merge order: merge `sprint/2026-11-12` after `feature/brutal-ui`. Conflicts are expected with
  `origin/feature/SOCIAL-feed-enhancements` in `ui.tsx` (see the phase 1 handoff).

## Security and privacy

No network use at runtime, no new dependency. The preview database and account were disposable and kept in the scratchpad.
