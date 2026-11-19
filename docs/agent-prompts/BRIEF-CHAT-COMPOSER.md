# CHAT-COMPOSER brief

Task: the chat message box looks wrong when focused and hides long text. Leader request 2026-11-13,
no Issue. Owner: shared (Chat). Branch `sprint/2026-11-12`. Handoff: `docs/handoffs/CHAT-COMPOSER.md`
(create from `templates/HANDOFF_TEMPLATE.md`), plus one line in `docs/handoffs/INDEX.md`.

## BRIEF 01 — composer focus and growing input

**Goal.**
1. On web, focusing the message box shows the browser's default rectangular outline on the inner
   `TextInput`, inside the rounded pill. Remove that inner outline and show focus on the **pill** instead:
   border `colors.primary`, width 3 (same focus look as `BiteButton`, `src/components/ui.tsx:150-154`).
   Focus must stay visible (accessibility); do not just delete it.
2. Typing a long message keeps one line and hides the rest (`numberOfLines={1}`, no height growth on web).
   The box must grow with the text from one line up to the existing `maxHeight: 120`, then scroll
   inside. After sending (text cleared), it shrinks back to one line.

3. (Added by leader.) On web with a hardware keyboard, **Enter sends** and **Shift+Enter inserts a new line**.
   Enter does nothing while sending is disabled (busy, empty, `sentOne`) and never inserts a newline then.
   IME composition (e.g. Chinese/Vietnamese input, `nativeEvent.isComposing`) must not send. Native unchanged.

**Acceptance.**
- Web 390 px and 1280 px, Day and Night: focused pill has a rounded primary border, no square outline inside.
- Five lines of text: the box shows them all (grows); 20 lines: box stops at 120 px and scrolls; the
  Send button stays aligned to the bottom (row already uses `alignItems: 'flex-end'`).
- Sending clears and shrinks the box. Placeholder text unchanged. Native behavior not worse.

**Allowed files.**
- `apps/client/src/chat/ChatView.tsx` (composer block around lines 285-298 only)
- `apps/client/e2e/demo-journey.mjs` (add assertions in the existing Chat step only)
- `docs/handoffs/CHAT-COMPOSER.md`, `docs/handoffs/INDEX.md`

**Reuse.**
- Composer: `src/chat/ChatView.tsx:286-291` (pill `View` + `TextInput`).
- Focus color pattern: `src/components/ui.tsx:145-154`.
- Theme tokens: `colors` already imported in ChatView (read at render; do not cache colors at module load).

**Steps.**
1. Add `focused` state on the `TextInput` (`onFocus` keeps the existing `setExtrasOpen(false)` call; add `onBlur`). Pill border: focused → `colors.primary`, width 3; else unchanged. Adjust padding so the text does not shift by 1 px when the border width changes (e.g. `paddingHorizontal` 15 when focused).
2. Remove the web outline on the input: `outlineStyle: 'none'` (web only, via `Platform.OS === 'web'`; cast the style if TS complains, like other RN-web style props in the codebase if any).
3. Auto-grow: drop `numberOfLines={1}`; keep a `inputHeight` state updated from `onContentSizeChange` (`e.nativeEvent.contentSize.height`), and set `height: Math.min(120, Math.max(MIN, h))` where MIN fits one line (about 28 + vertical padding). Reset when `text` becomes empty.
4. In `e2e/demo-journey.mjs` Chat step: fill a 6-line message, assert the textbox height > 60 px; fill 30 lines, assert height <= 124 px; send or clear, assert height back under 60 px. Screenshot `chat-composer-long`.
5. Enter/Shift+Enter: in the web `TextInput`, `onKeyPress` (RN-web passes the DOM event as `nativeEvent`): if `key === 'Enter'` and not `shiftKey` and not `isComposing`, call `preventDefault()` and `sendMessage()` when it is allowed. In the e2e Chat step: type text, Shift+Enter, more text → box has two lines and nothing sent; press Enter → message appears in the thread and the box is empty.

**Checks.**
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/chat/ChatView.tsx e2e/demo-journey.mjs`
- `cd apps/client && npm test`
- `cd apps/client && node e2e/export-test.mjs && BITE_TEST_PYTHON=$PWD/../../.venv/bin/python node e2e/demo-journey.mjs` (must stay all-pass, Day and Night)
- Open the `chat-composer-long` screenshots (Day and Night) and describe them in the handoff.

**Stop if.** `onContentSizeChange` does not fire on web for this input (report what you saw, do not add a dependency);
the fix needs changes outside the composer block or to shared `ui.tsx`/tokens; any existing e2e step fails.
