
## UIFIX-03
- Changed: apps/client/src/components/MealJournal.tsx (journal and record-sheet texts use `dateLabel(date)`), apps/client/src/profile/ProfileBento.tsx (spend value `NT$ n`, also feeds the accessibility label).
- Checks: typecheck pass; lint 0 errors (24 pre-existing warnings); npm test 132/132 pass.
- Not run: manual UI check. No tests expected the old strings.

## UIFIX-01
- Changed: `apps/client/src/components/PostComposer.tsx` (new optional `initialPurpose`, default `'blog'`), `apps/client/app/(tabs)/social.tsx` (`composerPurpose` state; Ask the campus -> `'question'`; dish reference and empty-state "Create a post" -> `'blog'`; reset to `'blog'` on close/created).
- Checks (apps/client): typecheck pass; lint 0 errors (24 warnings); npm test 132 pass, 0 fail.
- Not run: manual UI.

## UIFIX-02
- Changed: RightNow.tsx (title 2 lines, card width 220->260), Tickets.tsx (title 2 lines).
- Checks: typecheck pass; lint 0 errors; npm test pass; not run: manual UI at 390/820 px.

## UIFIX-04
- Files: ui.tsx (BiteChip hitSlop 6/4), BibiSearch.tsx (idea chips top/bottom 7, send hitSlop 4), RightNow.tsx (All tables link hitSlop 14/14/8/8).
- Checks: typecheck pass; lint 0 errors (24 pre-existing warnings); npm test 132/132 pass.
- Not run: manual visual check at 390/1280 px.
