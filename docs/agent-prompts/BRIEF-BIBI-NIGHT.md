# BIBI-NIGHT brief

Task: in the Night Market theme the Bibi idea chips are unreadable (dark text on a dark chip, on the amber hero).
Leader request 2026-11-13, no Issue. Owner: shared. Branch `sprint/2026-11-12`.
Handoff: append a short section to `docs/handoffs/BIBI-AGY.md` (same component).
Evidence: `.cache/demo-journey/browser/night-bibi-results.png` (chips "Noodles under 100", "Something vegetarian", ...).

## BRIEF 01

**Cause.** `apps/client/src/components/BibiSearch.tsx:124-126`: chip background `palette.surface` (dark at night),
text `palette.onAccent` (dark). The hero stays amber in both themes (`palette.amber`, line 131), and the prompt
input already uses fixed light colors (`#FFF4E0` background, `#1B1B1B` text, lines 141-145).

**Goal / acceptance.** Every text on the amber hero is readable in Day and Night:
idea chips, heading, the input text and placeholder. Chips look the same as today in Day.
Contrast of chip text on chip background ≥ 4.5:1 in both themes.

**Allowed files.** `apps/client/src/components/BibiSearch.tsx` (hero block, lines ~120-150), `docs/handoffs/BIBI-AGY.md`.

**Steps.**
1. Give the chips the same fixed light surface as the input (`#FFF4E0`, pressed a slightly darker fixed cream such as `#FFE7BD`),
   text `#1B1B1B`, border `#1B1B1B`. Prefer one local constant object (e.g. `HERO = { field, fieldPressed, ink }`) reused by the
   input and chips, instead of repeating hex values. Do not change `tokens.ts`.
2. Check the input placeholder color is readable on `#FFF4E0` in Night (it may use a theme token); if not, use a fixed muted dark (e.g. `#5C5346`).
3. Check the heading text (`palette.onAccent`) on amber in Night; fix only if it is unreadable.
4. Re-run the e2e and open the night and day Bibi screenshots; describe them in the handoff.

**Checks.**
- `cd apps/client && npx tsc --noEmit && npx eslint src/components/BibiSearch.tsx && npm test`
- `cd apps/client && node e2e/export-test.mjs && BITE_TEST_PYTHON=$PWD/../../.venv/bin/python node e2e/demo-journey.mjs` (all pass)
- Open `.cache/demo-journey/browser/night-bibi-results.png` and `day-bibi-results.png`.

**Stop if.** The fix needs shared tokens or other components changed.
