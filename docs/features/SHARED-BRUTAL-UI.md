# BITE Brutal UI: design system v2 and rollout

Date: 2026-11-11. Leader decision in a direct conversation; no GitHub Issue yet.
Task reference: SHARED-BRUTAL-UI. Status: **APPROVED by the leader; phase 1 in progress on
branch `feature/brutal-ui`.** This supersedes the "Club" look in `DESIGN_SYSTEM.md` once merged.
Visual reference: the "BITE Style Lab" canvas (private Artifact owned by the leader), boards
B and 1–4.

## In short

- **Look:** playful neo-brutalism. Cream paper, thick ink outlines, hard offset shadows with
  no blur, saturated food colors, sticker tags.
- **Local motifs per area:** Night Market neon (dark mode), thermal receipt (BITE Vision and
  Meal Tickets), sticker zine (Food Passport and Memories), bento grid (Profile and Planner).
- **Food pictures:** a set of 16 dish illustrations chosen by dish category. Real team photos
  replace them later, dish by dish.
- **Motion:** one memorable launch moment, then small, quick feedback. Reduced-motion
  settings are respected everywhere.

## 1. Tokens

| Token | Value | Use |
|---|---|---|
| `paper` | `#FFF4E0` | App background |
| `surface` | `#FFFFFF` | Cards, inputs, tab dock |
| `ink` | `#1B1B1B` | Text, outlines, hard shadows |
| `inkSoft` | `#4A4A4A` | Secondary text (≥ 7:1 on paper) |
| `forest` | `#1E7A55` | Primary action, success |
| `amber` | `#FFC531` | Highlight, featured card |
| `tomato` | `#FF6B4A` | Spicy, streak, alerts that are not errors |
| `coral` | `#FF8A6B` | Secondary food color |
| `mint` | `#8FE3C0` | Selected tab, vegetarian, positive chips |
| `pink` | `#FFB3C7` | Social, friends |
| `error` | `#AE2837` | Errors only |

- **Outline:** 2.5 px `ink` on cards, buttons and inputs; 2 px on chips and small tiles.
- **Shadow:** hard offset with no blur. 4×4 px for cards and buttons, 6×6 px for the hero
  card, 3×3 px for small controls. React Native 0.76+ `boxShadow` works on iOS, Android and web.
- **Radius:** 16 px cards, 999 px chips, 14 px buttons, 20 px tab dock.
- **Type:** Unbounded 700/800 for display; Space Grotesk 400/500/700 for body. Both are SIL OFL
  fonts and are bundled locally, with no runtime download.
- **Touch targets:** at least 48 px.

## 2. Components (shared, `apps/client/src/components/ui.tsx`)

| Component | Brutal treatment |
|---|---|
| `BiteButton` | Ink outline, hard shadow; pressing moves the button 2 px into its shadow |
| `BiteCard` | White or amber slab, outline, 4 px shadow |
| `BiteInput` | Outline, 4 px shadow, 52 px tall |
| Chip (new `BiteChip`) | Pill, 2 px outline, filled when selected, springs slightly on select |
| `BiteTabBar` | Floating dock: outline, shadow; the active tab is a mint pill |
| `DishArt` (new) | Category illustration on a colored tile; shows the dish photo instead once one exists |
| `LaunchIntro` (new) | One-time launch animation (section 4) |

## 3. Dish illustrations

- **Categories (16):** rice, noodle, soup, dumpling, bao, toast, sandwich, burger, wrap, omelet,
  pancake, snack, drinks, combo, dessert, and a fallback plate.
- These cover all 15 categories in the Food owner's campus catalog of 162 Xiao Chi Bu dishes.
- **Category rule, in order:**
  1. The `Category:` field in the dish description.
  2. Keywords in the dish name.
  3. The dish `tags`.
  4. The fallback plate.

  The rule runs on the client only, so no schema change is needed.
- **Source:** `scripts/dish_art/generate.py` (Python) writes the SVG sources;
  `scripts/dish_art/render.mjs` renders them to PNG in `apps/client/assets/dishes/`.
  Edit the generator, not the PNGs.
- **Later:** dish photos chosen from the BITE Vision photo set need a dish image field
  (migration 0018, Food owner approval). `DishArt` already accepts an optional photo.

## 4. Motion

| Moment | What happens | Duration |
|---|---|---|
| **Launch intro** (once per app start) | Cream screen; the noodle-bowl sticker drops in and bounces, `BITE.` letters pop in one after another, an "NTHU" stamp lands at an angle, then the whole layer slides up to reveal the app. Tap to skip. | ~1.6 s |
| Screen enter | Content fades in and rises 8 px; list cards stagger by 40 ms (first 6 only) | 240 ms |
| Press | Button or card moves 2 px into its shadow, then springs back | 90 ms |
| Chip select | Small spring scale 1 → 1.06 → 1 | 180 ms |
| Tab change | Active pill slides to the new tab | 220 ms |

Rules:
- Reanimated only: native and web, no new dependency.
- Animate `transform` and `opacity` only.
- No continuous loops.
- With **reduced motion**, the intro shows the final frame for 300 ms, and the other effects become instant.

## 5. Rollout

| Phase | When | Who | What |
|---|---|---|---|
| 1 ✅ | 11-11 to 11-12, branch `feature/brutal-ui` | Leader + agent | This spec, tokens, fonts, shared primitives, tab dock, `DishArt` and illustrations, launch intro, press feedback. Done: see [handoff](../handoffs/SHARED-BRUTAL-UI.md) |
| 2 | After the base merge (11-13) | Leader | Merge `feature/brutal-ui` into the base; fix conflicts in shared files once |
| 3 | 11-13 to 11-17 | Each owner, on their screens | Discover hero card + `DishArt` (Food) ✅; Social feed (Social); Table/Passport sticker zine (Together); Profile bento (shared) ✅. See [phase 3 handoff](../handoffs/SHARED-BRUTAL-UI-PHASE3.md) |
| 4 | With BITE Vision | Leader | Receipt result screen |
| 5 | After the pitch | Shared | Night Market dark mode (needs theme switching in `tokens.ts`) |

Feature freeze on 11-18 applies: phases 1–3 must be merged by then, and later polish waits
until after the pitch.

## 6. Acceptance (phase 1)

1. `npm run typecheck`, `npm run lint`, `npm test` pass; backend tests unchanged.
2. Every dish in the campus catalog resolves to a category illustration (unit test).
3. Launch intro plays once per start, can be skipped by tap, and respects reduced motion.
4. Text contrast ≥ 4.5:1; touch targets ≥ 48 px.
5. Web export renders the new look; screenshot evidence in the handoff.

## 7. Risks

| Risk | Mitigation |
|---|---|
| Merge conflicts with the Social branch, which also edits `tokens.ts` and `ui.tsx` | Merge the base first, then this branch; keep component APIs unchanged so screens need no edits |
| The Social branch committed about 3,700 cache files (`.cache/npm`, `.cache/pip`) | Exclude `.cache/` when merging; ask the Social owner to remove them |
| Hard shadows look different on Android | `boxShadow` is supported on the new architecture; check on a real Android phone in phase 3 |
| Intro feels slow on repeat opens | Once per app start, skippable, ~1.6 s |
