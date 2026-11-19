# BRIEF-UIFIX-01 — "Ask the campus" opens the composer as a Question

**Goal.** On the Feed, the button **Ask the campus** opens "Create a post" with **Meal blog** pre-selected. A tester expects to ask a question. Make that button open the composer with **Question** selected. Every other way of opening the composer keeps **Meal blog** as today.

**Acceptance**
- Feed → Ask the campus → the composer shows **Question** selected.
- A dish's "Post about it" (which sets `reference`) still opens with **Meal blog** selected.
- The user can still switch purpose inside the composer.
- Tutorial steps `feed-open` / `feed-close` still complete (no change to their calls).

**Allowed files**
- `apps/client/src/components/PostComposer.tsx`
- `apps/client/app/(tabs)/social.tsx`

**Reuse**
- `PostComposer` props at `src/components/PostComposer.tsx:11-14`; purpose state at `:17` (`useState<PostPurpose>('blog')`).
- Composer is rendered at `app/(tabs)/social.tsx:140-144`; the button at `:102` calls `setComposer(true)`.

**Contract**
- New optional prop on `PostComposer`: `initialPurpose?: PostPurpose` (default `'blog'`), used only as the initial value of `purpose`.
- In `social.tsx`, keep one extra piece of state for the purpose to open with: Ask the campus sets `'question'`; any path that sets `reference` opens with `'blog'`.

**Steps**
1. Add the prop and use it as the `useState` initial value.
2. In `social.tsx`, store the purpose when opening; pass it as `initialPurpose`. Ask the campus → `'question'`. Reset to `'blog'` when the sheet closes.
3. Do not change any text, styling or tutorial ids.

**Checks**
- `cd apps/client && npm run typecheck && npm run lint && npm test`

**Stop if** `PostPurpose` has no `'question'` value, or the composer is opened from other files that would need changes.

**Handoff** `docs/handoffs/UIFIX.md` (append a section "UIFIX-01").

**Depends on** none.
