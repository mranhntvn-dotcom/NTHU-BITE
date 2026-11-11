# SHARED-PROGRESSION-FRONTEND Handoff — themes, Planner redesign, progression UI

**Owner:** leader (direct request, no Issue number)
**AI agent used:** Claude Code (leader/front-end role; Codex = backend, Antigravity = tests)
**Branch:** `agent/progression-frontend` (from `sprint/2026-11-12`); local only, not pushed
**Date:** 2026-11-12
**Spec:** [SHARED-PROGRESSION](../features/SHARED-PROGRESSION.md), sections 1, 3–5, 7 and 8

## Summary

- **Theme engine: Day "Receipt" and Night "Night Market".**
  - `tokens.ts` now holds `DAY` and `NIGHT` palettes. `applyTheme()` rewrites `palette` and `colors` in
    place, `layout` rebuilds itself, and `ThemeProvider` remounts the tree under `AuthProvider` (so nobody is signed out).
  - Settings › Appearance offers Auto, Day and Night Market. Auto is night from 18:00 to 05:00 Taipei time, re-checked when the app returns to the
    foreground, so an open form is never remounted.
  - New tokens: `onAccent` (dark text on bright fills in both themes), `shadow` (lantern pink at night) and `onPrimary`.
  - Bibi keeps its day colors.
  - Space Mono (OFL) is bundled for receipt numbers.
- **Planner redesign** (Food screen, front end only, same APIs, logic unchanged):
  - a week strip where each day shows its planned total;
  - the day plan as a thermal receipt (`Receipt` component) with dish art, a TOTAL line, a budget bar and a PLANNED or PREVIEW stamp;
  - four nutrition meters that show `?` for unknown values;
  - mode tiles, chips and a budget stepper in the build sheet;
  - plan options as receipts you can swipe through.

  The file went from 813 to about 500 lines.
- **Progression UI** (contract v1 client in `src/api/progress.ts`):
  - **Club Pass** (`app/progress.tsx`): level card, daily and weekly quest tickets with Claim, Food Passport stamp page and
    milestones, badge shelf, and leaderboard (friends, faculty or campus; season or all time).
  - **Reward receipt** sheet with "Equip now".
  - **Discover:** a "Today's quests" strip, which also prints unseen unlocks once and then marks them seen.
  - **Profile:** a level chip that opens the Club Pass; `?studio=1` opens the Studio.
  - **Studio:** rarity rings and lock badges on colorways. Locked items can be **tried on**, but Save is blocked
    while one is worn; a banner shows the unlock rule and an inline "Buy · N coins" for shop items.
  - **Settings › Club Pass privacy:** six switches that save at once.
  - **Person profile:** a public progress card (level, frame, closet, stamps, streaks, badges) that shows only the fields the person allows.
- **Fixes:** the Profile bento treated `spend_coverage` and `nutrition_coverage` as fractions, but they are counts.

## Changed files (client only)

| Path | Change |
|---|---|
| `src/components/tokens.ts`, `ui.tsx`, `BiteTabBar.tsx`, `Bibi.tsx`, `ClubHero.tsx`, `LaunchIntro.tsx`, `DiscoverTables.tsx`, `ClubProfile.tsx`, `PhotoBooth.tsx`, `app/(tabs)/social.tsx`, `src/profile/BannerSurface.tsx` | Theme-aware colors; dark text on bright fills |
| `src/theme/ThemeProvider.tsx`, `src/theme/resolve.ts` (new) | Preference storage (localStorage on web, SecureStore on native), Auto rule, remount |
| `app/_layout.tsx` | ThemeProvider, Space Mono fonts, `progress` route |
| `assets/fonts/BiteMono*.ttf`, `SpaceMono-OFL.txt` (new) | Space Mono 400/700 |
| `src/components/Receipt.tsx`, `src/planner/PlannerParts.tsx` (new), `app/(tabs)/planner.tsx` | Planner redesign |
| `src/api/progress.ts` (new), `src/api/client.ts` | Progression client |
| `src/progress/*` (new), `app/progress.tsx` (new) | Club Pass and the progression components |
| `app/(tabs)/index.tsx`, `app/(tabs)/profile.tsx`, `app/settings.tsx`, `app/person.tsx` | Entry points |
| `src/avatar/AvatarStudio.tsx`, `src/avatar/studio/StudioOptions.tsx` | Locks, try-on and shop |
| `src/profile/ProfileBento.tsx` | Tile text color per fill; coverage fix |
| `tests/theme.test.mjs`, `tests/progress-locks.test.mjs` (new) | Theme rules, real-palette contrast, locks |

No API or schema change in this branch. The new `progress` route is a shared navigation change, covered by the
leader's approval in `DECISIONS.md` (2026-11-12).

## Actual tests and results

- `npx tsc --noEmit` passed. `npm test` passed: 123 tests, 0 failed. ESLint on the touched files: 0 errors; the warnings were there before.
- Manual web check (Chromium; 390×844 and 1280×860; disposable DB): Discover and Profile in Night Market,
  Planner in Day and Night. No page errors. Screenshots are in the scratchpad preview folder.
- **Integrated with the real progression backend** (merged into `sprint/2026-11-12`). On web against a disposable DB:
  - Discover quest strip (LV 4, 1 ready).
  - Club Pass: claiming "Try something new" printed the reward receipt, and XP went 10 → 40 and coins 180 → 190, matching the server.
  - Passport stamps, 9 milestones, bronze badges and the friends leaderboard all showed.
  - In the Studio (Night Market theme), trying on the Legendary golden hoodie showed lock badges on 5 rare swatches,
    the LEGENDARY rule banner (0/30), and a disabled Save. The server separately returns 422 `This item is locked. …`.
  - No page errors. Screenshots: `.cache/progression-ui/`.
- `make test` on the merged sprint branch passed: backend 587, scripts 54 (3 skipped), client 126, ESLint 0 errors.
- Not run: native iOS/Android, Playwright e2e.

## Known problems and follow-up

- The Table lobby nameplate and the Feed author chip (spec section 4) are not done yet. They touch Together- and
  Social-owned files and need a batched public-progress read to avoid one request per member.
- Rarity is lower case in the progression API (contract clarified). The wardrobe catalog's swatch `rarity` stays capitalized, and the client normalizes both.
- An Auto theme change while the app stays open waits until the app is next foregrounded (by design).
- The Planner screen is a Food-owner file, so the Food owner should review it.

## Security and privacy

No new network use at runtime. The theme preference is device-local. Visitors see progress only through
`/progress/users/{id}/public`, which the server filters by the owner's flags.
