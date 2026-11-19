# NATIVE-01 handoff

Files: `src/api/progress.ts` (PublicProgress.stamps.venues is a list), `src/progress/ProgressParts.tsx` (shows `venues.length`), `src/components/ui.tsx` (stable `ScrollArea` value via `useMemo` in Screen and BiteSheet; `Reveal` depends on the stable refs; KeyboardAvoidingView `'height'` on non-iOS), `src/chat/ChatView.tsx` (`'height'` on Android, scroll to end on `keyboardDidShow`).

Checks (apps/client): typecheck pass; lint 0 errors, 27 warnings (existing); npm test 141/141 pass.
Own-progress `stamps.venues` (number, `src/api/progress.ts:7`) left as is; only the public type changed. No other reader of public stamps.

Not run: Android/Expo Go, web visual check. Needs Android re-test: view other profile, Feed tutorial scroll, chat input with keyboard (and Screen/BiteSheet forms).
