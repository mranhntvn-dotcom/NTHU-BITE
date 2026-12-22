# SHARED-README-SHOWCASE

- **Assignment** — Direct request for a product-focused README with illustrations
- **Owner scope** — Shared documentation and media assets
- **Base** — GitHub `main` at `5326c03`
- **Status** — Ready for review

## Changes

- The [root README](../../README.md) introduces the campus dining workflow, shows the app in use, and gives a local quickstart and architecture map.
- [README media](../media/readme/) contains an illustrated banner and three screenshots from the local web app. The Planner account and data used for interaction were disposable. The Vision screenshot excludes the source dish photograph.
- The update contains documentation and raster assets. API, schema, build, and app code are unchanged.

## Verification

- Checked 28 README links and all four images. GitHub's Markdown renderer accepted the cover, screenshot gallery, details panel, and Mermaid block.
- Migrated a fresh SQLite database, imported two demo canteens and eight dishes, and started the documented FastAPI and Expo web commands. Edge registered a test account and displayed all eight dishes.
- Verified the three app screenshots with the campus map, a saved plan, and the confirmed Dish Vision result for catalog item 2098.
- Native device checks and full regression suites were outside this documentation task.

## Illustration

The built-in ImageGen tool generated [the night-market banner](../media/readme/night-market.webp).
It was resized to 1800 × 600 and encoded as WebP for the README.

<details>
  <summary>Image prompt</summary>

Use case: illustration-story. Asset type: cinematic panoramic GitHub README hero for NTHU BITE, an NTHU campus food and social app. Create an energetic Taiwanese campus night-market editorial illustration in a wide 3:1 banner composition, with a lively low-angle evening food-stall scene inspired by Hsinchu. An inviting group of university friends in everyday casual clothes sit around a table of bento, curry rice and noodle bowls. Oversized croquette curry donburi and a natural swirl of steam form the foreground focal point. Layer campus paths, hanging lanterns and diners in the distance. Sophisticated screen-printed travel-poster art direction with bold ink outlines, charcoal, orange-red and golden lamps against plum-blue evening shadows, touches of mint, grainy paper texture and cinematic contrast. Strong visual hierarchy and edge-to-edge art. The same illustration should read clearly displayed 900 pixels wide. Keep the focal table and heads comfortably inside an inner safe area for panoramic cropping. No lettering of any kind, logos, badges, phone mockups, interface, signatures or watermarks. No licensed characters or architectural claims. Full-bleed image.

</details>
