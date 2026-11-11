# NTHU BITE design directions

An isolated, interactive visual exploration requested by the project leader on
2026-11-08. This is a disposable browser prototype, not the Expo application's
new implementation. Select a direction before promoting it into production code.

## Run

From the repository root:

```bash
python3 -m http.server 4178 --bind 127.0.0.1 --directory design/prototypes/bite-directions
```

Open http://127.0.0.1:4178. Use the floating picker, keys 1/2/3 or left/right
arrows. R replays the entrance. Shortcuts do not intercept typing or modal
interactions. Selection persists in `?v=1`, `?v=2` or `?v=3`.

All runtime assets are local. No package installation, API key, user account,
Gemini request, backend service or database is required. State exists only in
memory and resets on reload; the URL retains the design selection.

## Directions

| Direction | Design axis | Strength | Tradeoff |
| --- | --- | --- | --- |
| Journal | Photo-led editorial, serif headings, vertical navigation, spacious composition | Food and campus stories feel considered | Tall editorial content requires more scrolling on phones |
| Club | Mascot-led social space, rounded display type, horizontal desktop navigation, warm color blocks | Approachable daily use and a recognizable Bibi identity | Deliberately playful rather than neutral |
| Night Market | Dark player hub, denser party finder, lime accents, monospace metadata and CP hierarchy | Strong fit for the proposed Table and achievement features | A game identity may appeal less to utility-first users |

Discover has a separate composition per direction. Planner, Feed, Table and
Profile share feature semantics, with each direction's typography, tokens,
navigation and surface treatments. The picker is exploration chrome rather than
part of the proposed product; its canonical styles are kept separate.

## Interactive scope

- Discover: sample filters, search, sort, saved state, constrained random choice,
  meal details and adding meals to the sample planner.
- Planner: day selection, meal logging and copying a plan to the next sample day.
- Feed: audience filters, likes, comments and composing a local sample post.
- Table: sample lobby filtering, creating/joining/leaving tables and local chat.
- Profile: campus/faculty leaderboard, clickable schematic food heatmap,
  achievements and photobooth scrapbook.
- Photobooth: sample PNG download and a consent step before local Feed sharing.
- Shared: notifications, settings, keyboard-accessible native dialogs, reduced
  motion, responsive sidebar/top navigation and five-item phone navigation.

Bibi uses a deliberately limited sample parser, visibly labeled as a UI demo.
It does not claim to understand arbitrary natural language or contact Gemini.
Food photographs, menu prices, nutrients, people, visits and scores are illustrative.
The heatmap is a schematic diagram, not a georeferenced map or precise location history.

## Motion and accessibility

GSAP 3.13.0 handles finite title/mascot entrances and modal feedback. Variant
switches have no outgoing crossfade. GSAP contexts are reverted on remount;
`prefers-reduced-motion` and the sample Reduce motion setting disable animation.
Buttons respond with short CSS feedback. There are no autonomous loops,
scroll-jacking or continuously animated backgrounds.

When a direction is chosen, native Expo implementation should retain the existing
Expo Router and use the installed Reanimated/Gesture Handler stack for native
motion. This prototype does not add DOM/GSAP dependencies to the native client.

## Verification

Uses Playwright already installed for the client:

```bash
node design/prototypes/bite-directions/verify.mjs
```

The server must be running. Optional override: `BITE_DESIGN_URL`.
Screenshots and the result journal are written to ignored
`.cache/bite-design-directions/`.

The browser check covers all 15 direction/tab combinations at 320, 390, 768,
1280 and 1440 pixels, no horizontal overflow, image loading, picker/keyboard
behavior, the main sample workflows, escaped user text, sharing consent,
PNG download, reduced motion and modal focus/Escape behavior.

The separate taste-skill gate reported **GATE: ERROR**: its browser resolver did
not find a Chrome installation, and its static copy linter cannot see this
module-rendered application's main content. Per that tool's instruction, the
failed gate was not rerun. The existing Playwright Chromium was used for the
explicit browser verification above. This is not a taste-gate pass.

Native iOS/Android, real API integration, a screen-reader audit and production
performance acceptance have not been verified. No production backend/client
tests were rerun for this isolated browser-only prototype.

## Assets and sources

- Food photographs: the existing approved source catalog at
  `docs/data/demo-food-images.json`, copied with provenance to
  `assets/photo-credits.json`. Downloads use cropped WebP derivatives.
  These are stand-ins, not photographs of verified NTHU dishes.
- GSAP: locally vendored 3.13.0 UMD build. See `assets/GSAP-README.md` and
  https://gsap.com/standard-license. API references:
  https://gsap.com/docs/v3/GSAP/gsap.context()/ and
  https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/.
- Lucide: locally vendored 0.468.0 UMD build, ISC license in
  `assets/LUCIDE-LICENSE.txt`.
- Google Fonts: DM Sans, DM Serif Display, Bricolage Grotesque and Space Mono,
  downloaded locally with their OFL files in assets. Downloaded font filenames
  use `.woff2`; the Google Fonts response supplied TrueType data and declares
  `format('truetype')` in `fonts.css`.
- Bibi is an original code-native SVG bun, following the existing project mascot
  concept. It does not call an image-generation service.

Skills applied: design-taste-frontend, ui-ux-pro-max, prototype, gsap-core and
webapp-testing; animate-expo informed the future native adaptation. The generic
marketing-page pattern returned by the UI search was not adopted as an app
navigation model. Existing project language and the requested five-tab app scope
take precedence over marketing-template prescriptions.
