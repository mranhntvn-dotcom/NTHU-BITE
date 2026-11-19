# BRIEF-NATIVE-01 — Native (Expo Go, Android tablet) fixes found in device testing

**Owner:** shared client. Direct leader report 2026-11-19 from an Android tablet and phone in Expo Go. Base: `main` working tree (uncommitted COLOR-PICKER and a ProfileBento/PlannerParts transform fix are present; do not touch or revert them). No commit, push or branch switch.

## Goal and acceptance
1. **Viewing another person's profile crashes** with "Objects are not valid as a React child (found: object with keys {canteen_id, name, tier})" in `PublicProgressCard` (`src/progress/ProgressParts.tsx:229`). The backend (`backend/app/modules/progression/public.py:37`) returns `stamps.venues` as a list of `{canteen_id, name, tier}`, but the client type says a number. Fix the client: the type matches the backend list, and the card shows the venue count (`venues.length`). Backend unchanged. Also check any other reader of `PublicProgress.stamps` (`grep -rn "stamps" src app`).
2. **Feed tutorial step fights the user's scroll** on native: when the user drags up, the page keeps scrolling back down and gets stuck. Cause: `Screen` (`src/components/ui.tsx:69`) and `BiteSheet` (`src/components/ui.tsx:256`) pass a new `{ scroll, content }` object to `ScrollArea.Provider` on every render, and `Reveal` (`src/components/ui.tsx:85-100`) lists `area` in its effect deps, so every re-render (the tutorial re-measures every 300 ms) re-runs `scrollTo`. Fix: give both providers a stable value (`useMemo` with the refs, or a ref-held object) and make `Reveal` depend on the stable refs, so it only scrolls on mount (no trigger) or when `trigger` changes, as its doc comment says. Do not change web behaviour.
3. **Chat input hidden by the keyboard on Android**: `src/chat/ChatView.tsx:157` uses `behavior={Platform.OS === 'ios' ? 'padding' : undefined}`; with Expo's edge-to-edge Android the window no longer resizes, so the input stays under the keyboard. Use a behaviour that works on Android too (`'height'` on Android, `'padding'` on iOS) and make sure the message list still scrolls to the newest message when the keyboard opens. Apply the same change to `Screen`'s and `BiteSheet`'s `KeyboardAvoidingView` (`src/components/ui.tsx:64`, `:244`) only if it does not change their web layout (web ignores it).

## Allowed files
- `apps/client/src/api/progress.ts`
- `apps/client/src/progress/ProgressParts.tsx`
- `apps/client/src/components/ui.tsx`
- `apps/client/src/chat/ChatView.tsx`
- `apps/client/tests/` (one new or updated `*.test.mjs` if a pure helper is added)
- `docs/handoffs/NATIVE-01.md` (new)

## Reuse
- `src/components/scrollArea.ts:6` `ScrollArea` context (keep its type).
- Existing `Reveal`, `Screen`, `BiteSheet`, `TutorialTarget` (`src/tutorial/context.tsx:32`, already depends on `area?.scroll`/`area?.content`, which stay stable).

## Steps
1. Fix item 1; show e.g. `3 DISH · 2 VENUE · 0 GOLD STAMPS` from the list length.
2. Fix item 2 in `ui.tsx` (both providers + `Reveal` deps).
3. Fix item 3 in `ChatView.tsx` (and `ui.tsx` if safe).
4. Run the checks. On web (http://localhost:8081 is running), confirm Feed and Chat still look the same; you cannot run Android, say so.

## Checks
- `cd apps/client && npm run typecheck && npm run lint && npm test`

## Stop if
- The public progress API is used elsewhere with `venues` as a number (backend or other clients): report instead of guessing.
- A stable `ScrollArea` value breaks `TutorialTarget` scrolling (it must still scroll the target into view once on activation).

## Handoff
`docs/handoffs/NATIVE-01.md`: changes, check output, what needs an Android re-test.

## Depends on
None.
