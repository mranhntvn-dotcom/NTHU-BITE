# T04 — First-run guide (3 steps)

> **Replaced (2026-11-15).** Anh built an interactive tutorial instead (`feature/tutorial`,
> `docs/handoffs/SHARED-TUTORIAL.md`). Do not build this task.

**Why.** The slide says: "To prevent intervention, put tutorial/description in the app."
The app has none today; after sign-in the user lands on Discover with no explanation.

**Where.** Mount once in `app/(tabs)/_layout.tsx` as an overlay (not a new route). Storage
pattern to copy: `readPreference`/`writePreference` in `src/theme/ThemeProvider.tsx`
(web `localStorage`, native `expo-secure-store`, all in try/catch).

## Do
- `src/onboarding/seen.ts` (pure, no React Native import): `readSeen(store)`, `markSeen(store)`,
  `store = { get(key), set(key, value) }`, key `nthu-bite.onboarding.v1`; errors → "not seen".
- `src/onboarding/store.ts`: the real store (pattern above).
- `src/onboarding/FirstRunGuide.tsx`: one card, three steps, Back / Next / Skip, last button Start:
  1. **Ask Bibi** — "Tell Bibi what you feel like and your budget. Bibi picks real dishes."
  2. **Find the stall** — "Each dish shows its stall and Chinese name, like the signboard."
  3. **Eat together** — "Join an open table or start one at a canteen, then chat with your table."
- Settings (`app/settings.tsx`): button "Show the guide again" that resets the flag.
- `tests/onboarding.test.mjs` with a fake in-memory store: unseen by default, seen after
  `markSeen`, a throwing store → unseen.

## Don't
New dependencies, new routes, changes to other screens.

## Done when
A new account sees the guide once; Skip/Start hides it for good; Settings shows it again;
works at 390/1280 px, Day/Night, and on a phone; checks pass.
Commit: `Onboarding: three-step first-run guide with skip and replay`
