# BRIEF-QUEST-02 — Client: wardrobe + shop icon buttons, daily check-in

**Task:** QUEST (leader request 2026-11-20). Branch `feature/demo-polish`. **Owner:** Sonnet implementer. **Depends on:** BRIEF-QUEST-01 (read its handoff `docs/handoffs/QUEST.md` §01 for the real JSON).

## Acceptance
1. **Profile avatar tile.** Replace the single "Customize" pill (`apps/client/src/profile/ProfileBento.tsx:84-97`, `AvatarTile`) with **two round icon buttons** side by side, in the same spot and style family:
   - **Clothes icon** (a shirt/hanger icon from the icon set already used by `BiteIcon`) → opens the existing Avatar Studio exactly as "Customize" does now. `accessibilityLabel="Customize avatar"`.
   - **Cart icon** → opens a new **Shop** sheet. `accessibilityLabel="Open shop"`.
   - Both are at least 44×44 pt.
2. **Shop sheet** (`BiteSheet`, title "Shop · today")
   - Shows coin balance from `GET /progression/me`, a "New items in HH:MM" countdown from `refreshes_at`, and the 4 items from `GET /progression/shop`.
   - Each item shows its icon (`icon` → existing avatar icon assets, same lookup the Studio uses), label, rarity chip and price.
   - Its button reads "Buy · N coins", "Owned", or is disabled with "Need N more" when the balance is short.
   - Buying calls the existing `api.buyItem`, refreshes balance and list, and shows the server error text on failure.
   - After a purchase, show a "Wear it" button that opens the Studio.
3. **Daily check-in card**
   - On Profile, above the stats (or in the Club Pass area if that is where coins/quests already show — reuse the existing progress UI), show "Day N check-in · +X coins" with a "Claim" button while `daily.claimed_today` is false.
   - After claiming, show "Claimed · come back tomorrow for +Y" (Y = next day's reward) and a 7-dot streak row.
   - Errors (409 already claimed) quietly refresh the state.
4. Empty and loading states use the existing skeleton/empty components. All text is English.

## Allowed files
- `apps/client/src/profile/ProfileBento.tsx`
- `apps/client/app/(tabs)/profile.tsx` (only wiring the new buttons/sheet/card)
- `apps/client/src/progress/ShopSheet.tsx` (new)
- `apps/client/src/progress/DailyCheckIn.tsx` (new)
- `apps/client/src/api/progress.ts` (add `shop()`, `claimDaily()`, types for `daily`)
- `docs/handoffs/QUEST.md` (section "02")

## Reuse
- `api.buyItem` and the Studio buy flow `apps/client/src/avatar/AvatarStudio.tsx:99-120`; icon lookup used by the Studio for `item_*` icons.
- `BiteSheet`, `BiteButton`, `BiteChip`, `BiteError`, `IconButton`, `BiteIcon` from `src/components/ui` / `BiteIcon`.
- Progress UI in `apps/client/src/progress/ProgressParts.tsx`.

## Checks
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/profile src/progress src/api "app/(tabs)/profile.tsx"`
- `cd apps/client && PATH=../../.venv/bin:$PATH npm test`
- Manual web check:
  - Run `make dev`, sign in with a throwaway local account, open Profile at 1440×900 and at 390×844.
  - Both icon buttons work; the shop lists 4 items; buying with too few coins shows "Need N more"; claim the check-in, then claim again (no crash).
  - Stop the servers afterwards and say in the handoff what was or was not seen.

## Stop if
- The response shape in the QUEST handoff differs from §01 of this brief.
- The icon set has no clothes or cart glyph (report what is available instead of adding a dependency).

## Handoff
`docs/handoffs/QUEST.md`, section "02".
