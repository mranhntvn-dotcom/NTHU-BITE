# CHAT-COMPOSER handoff

Task: chat composer focus look and growing input (leader request 2026-11-13, no Issue; BRIEF 01).

## Changed
- `apps/client/src/chat/ChatView.tsx` composer block: `focused` state; pill border primary/3px when focused (padding 15 to avoid shift); web `outlineStyle: 'none'` on the inner input; `numberOfLines` dropped, height derived as `text ? clamp(44..120, contentSize) : 44` (so Send's `setText('')` shrinks it); web `onKeyPress`: Enter sends, Shift+Enter newline, IME composition never sends, Enter is swallowed (no newline) when sending is disabled.
- `apps/client/e2e/demo-journey.mjs` Chat step: 6 lines gives height > 60, 30 lines gives height <= 124, clearing returns < 60; then type, Shift+Enter, type gives two lines with nothing sent, Enter sends the message and the box is empty and < 60 px; screenshot `chat-composer-long`.
- No API/DB changes.

## Checks
- `npx tsc --noEmit`: pass
- `npx eslint src/chat/ChatView.tsx e2e/demo-journey.mjs`: 0 errors, 4 warnings, all react-hooks warnings on existing lines
- `npm test`: 121 pass, 0 fail
- `node e2e/export-test.mjs` and `demo-journey.mjs`: all PASS, Day and Night

## Screenshots (.cache/demo-journey/browser/{day,night}-chat-composer-long.png, 390 px)
Focused pill has a rounded green (Day) / teal (Night) border, no square inner outline. 30 lines of text fill the box at about 120 px and it is scrolled to the end ("line 30" at the bottom); the + and Send buttons stay aligned to the bottom.

## Not run
Native (iOS/Android) manual check; 1280 px focus screenshot (the e2e checks only the 390 px screenshot). Enter-while-disabled and IME composition are not covered by e2e.
