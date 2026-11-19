# SHARED-UI-DIRECTIONS Handoff — three interactive design directions

**Owner:** Shared design exploration, direct leader assignment  
**AI agent:** Codex  
**Branch / Issue:** `feature/accounts-together-reform`; no Issue supplied  
**Date:** 2026-11-08  
**Status:** Visual prototypes ready for selection; no production direction selected

**Base:** Existing mixed workspace, HEAD `46b1f79`, preserved.  
**Authorization:** The leader requests a UI/UX redesign using taste/UI skills,
then explicitly requests several styles to choose before development proceeds.
This authorizes the isolated comparison surface, not production feature rollout.

## Summary

Create three full-size, switchable NTHU BITE design directions: Journal, Club and
Night Market. They differ in layout, navigation, density, typography, personality
and hierarchy. Include Discover/Planner/Feed/Table/Profile, with interactive sample
leaderboard and food heatmap. No production source, design tokens, authentication,
API/schema, dependencies/lockfiles, real database or private media were changed.

## Changed files

- `design/prototypes/bite-directions/index.html`: isolated prototype host/picker.
- `styles.css`, `picker.css`: variant tokens/layouts and canonical picker chrome.
- `app.js`, `shared.js`: local fixture interactions and shared presentation.
- `variants/{journal,club,night}.js`: three distinct Discover/shell compositions.
- `assets/`: locally vendored motion/icons/fonts and permitted photo stand-ins,
  with provenance/license records. No remote runtime assets are required.
- `verify.mjs`: browser acceptance script using existing client Playwright.
- `README.md`: run instructions, design axes, scope and actual limitations.
- `.taste-skill/`: the taste tool's actual setup/error records; retained as evidence.
- This handoff: scope, verification and prepared review description.

## API / schema impact

None. The Gemini direction is acknowledged but no key was requested or read and
no AI/API integration was implemented. Prototype labels explicitly identify the
sample parser, menu values, people and scores as illustrative. The map is schematic.

## Actual validation

- `node design/prototypes/bite-directions/verify.mjs`: passed after fixing the
  observed small-screen grid overflow. Covers 3 directions × 5 tabs × 5 widths
  (320/390/768/1280/1440), loaded images and six direction/device screenshots.
- Sample workflows passed: search and budget bounds, add/log/copy presentation,
  table join/chat/create, Feed likes/comments and escaped markup, leaderboard,
  heatmap, photo-sharing consent, PNG download, picker state/URL persistence,
  keyboard input isolation, reduced-motion visibility and modal focus/Escape.
- Browser page/console errors: zero in that verification run.
- Visual review: desktop and phone screenshots inspected for all three directions.
- JavaScript syntax checked with Node; final static checks recorded in the result
  journal/final task response as applicable.
- Taste-specific gate: **GATE: ERROR**, not passed. It could not locate a system
  Chrome, and the static copy scanner found no module-rendered main content.
  Following its instruction, it was not rerun. Playwright's existing Chromium
  supplied the independent browser verification; these are different checks.
- Scope checker with `--owner together --base origin/main`: failed openly on the
  existing broad mixed workspace (4,613 paths at that check); new prototype paths
  are shared. No base/policy/exemptions changed. Full log:
  `.cache/bite-design-directions/scope.txt`.
- Backend tests, production Expo typecheck/lint/export, native devices, actual
  screen-reader operation and real-user usability testing: not run, because no
  production code was changed and these prototypes do not establish acceptance.

## Limitations / next steps

The leader selects Journal, Club, Night Market, or requests a focused revision.
Do not promote a direction or migrate saved data automatically. Production work
needs the selected design translated into Expo components, coordinated shared
token/navigation changes and separately approved feature/API contracts. Points,
new Table permissions, real recap data and Gemini remain separate implementations.
No push, merge, deployment or real account changes occurred.

## Security/privacy

Only synthetic in-memory data and existing permitted photo sources are used.
User-entered sample text is HTML-escaped; native dialogs contain keyboard focus.
Nothing is uploaded or sent to other people. Sharing updates only the prototype;
PNG downloads are created locally. There is no Instagram integration or image-based
calorie estimation. Sharing to a real Feed still needs server-enforced consent.

## Prepared PR description

**Title:** Add isolated NTHU BITE design direction prototypes

Provide a switchable comparison of Journal, Club and Night Market before choosing
the app's new visual direction. Include five interactive sample tabs, leaderboard,
schematic heatmap and GSAP motion without changing production app behavior.

Validation: Playwright checks all three directions and five tabs at five widths,
plus sample workflows, keyboard/dialog behavior, reduced motion and PNG export;
no browser errors. Taste gate could not run its system-Chrome checks, and the
mixed-workspace ownership gate fails openly. Native/API acceptance is not claimed.
