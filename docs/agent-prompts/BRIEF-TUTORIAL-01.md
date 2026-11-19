# BRIEF-TUTORIAL-01 — Native scroll-to-target

**Task ID:** SHARED-TUTORIAL · **Branch:** `feature/tutorial` (already checked out, dirty with this task's work: do not stash, switch or reset).

## Goal

On iOS/Android, when a tutorial step's control becomes the target, the screen or sheet scrolls so the control is visible, like web already does. Today native users only see "Scroll until the highlighted control is on screen."

## Acceptance

- Native: when `TutorialTarget` becomes active inside a `Screen` or `BiteSheet` scroll area, the scroll view scrolls so the target sits about a third from the top (`y - 120`, clamped at 0), animated unless reduced motion is on.
- Web behavior is unchanged (`scrollIntoView` with the 250 ms delay).
- Targets outside any scroll area (tab bar buttons) do nothing.
- No require cycle: `src/tutorial/context.tsx` must still not import `src/components/ui.tsx`.

## Allowed files

- `apps/client/src/components/scrollArea.ts` (new)
- `apps/client/src/components/ui.tsx` (only the `ScrollArea` context declaration and its import; no other change)
- `apps/client/src/tutorial/context.tsx`

## Reuse

- `ScrollArea` context: `apps/client/src/components/ui.tsx:76`, provided by `Screen` (`ui.tsx:65`) and `BiteSheet` (`ui.tsx:~254`).
- Native scroll pattern to copy: `Reveal` in `ui.tsx:83-100` (`measureLayout(parent, (_x, y) => area.scroll.current?.scrollTo({ y: Math.max(0, y - 24), animated: !reduced }))`).
- `TutorialTarget` effect: `apps/client/src/tutorial/context.tsx` (the `reveal` timeout for web).

## Steps

1. Create `src/components/scrollArea.ts` exporting the `ScrollArea` context with the exact same type as today (`{ scroll: RefObject<ScrollViewInstance | null>; content: RefObject<ViewInstance | null> } | null`).
2. In `ui.tsx`, delete the local `const ScrollArea = createContext...` and import it from `./scrollArea`. Nothing else in `ui.tsx` changes.
3. In `TutorialTarget` (`context.tsx`): read `useContext(ScrollArea)` and `useReducedMotion()` from `react-native-reanimated`. In the existing active effect, inside the same 250 ms timeout: on web keep `scrollIntoView`; on native call `ref.current.measureLayout(area.content.current, (_x, y) => area.scroll.current?.scrollTo({ y: Math.max(0, y - 120), animated: !reduced }), () => {})` when `area?.content.current` exists.
4. Update the `shortcut:` comment that says web only, since it no longer is.

## Checks

```bash
cd apps/client && npx tsc --noEmit && npx eslint src/components/ui.tsx src/components/scrollArea.ts src/tutorial && node --test tests/*.test.mjs
```

Report the real output. Native runtime cannot be run here: say so in the handoff.

## Stop if

- `measureLayout` typing needs a cast you are unsure about, or the change needs edits outside Allowed files.

## Handoff

Append a short "Native scroll-to-target" note to `docs/handoffs/SHARED-TUTORIAL.md` (Design notes) and replace the "Native: the active target is not scrolled into view automatically." line under Not verified with "Native scroll-to-target is implemented but not run on a device."

## Depends on

None.
