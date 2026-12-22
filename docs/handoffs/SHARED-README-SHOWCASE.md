# SHARED-README-SHOWCASE

- **Assignment** — Direct request for a product-focused README with illustrations
- **Owner scope** — Shared documentation and media assets
- **Base** — GitHub `main` at `5326c03`
- **Status** — Ready for review

## Changes

- The [root README](../../README.md) introduces the campus dining workflow, shows the app in use, and gives a local quickstart and architecture map.
- [README media](../media/readme/) contained an AI-generated banner and three screenshots from the local web app (replaced on 2026-12-23, see below). The Planner account and data used for interaction were disposable. The Vision screenshot excludes the source dish photograph.
- The update contains documentation and raster assets. API, schema, build, and app code are unchanged.

## Verification

- Checked 28 README links and all four images. GitHub's Markdown renderer accepted the cover, screenshot gallery, details panel, and Mermaid block.
- Migrated a fresh SQLite database, imported two demo canteens and eight dishes, and started the documented FastAPI and Expo web commands. Edge registered a test account and displayed all eight dishes.
- Verified the three app screenshots with the campus map, a saved plan, and the confirmed Dish Vision result for catalog item 2098.
- Native device checks and full regression suites were outside this documentation task.

## Illustration

The original banner was AI-generated. The leader rejected it on 2026-12-23, and it was removed.
The current Day and Night banners are drawn in code with the app's fonts, colors, mascot and dish
artwork. Edit [the source](../media/readme/source/hero.html), then capture its 1280 x 480 stage at 2x
with no page background. Add `#night` to the address for the Night version.

## Refresh on 2026-12-23

- **Assignment:** direct leader request for a more professional and lively README. Base `477a3c4`, branch `docs/readme-refresh`.
- **README:** new introduction, catalog facts, feature summary, product rules, quickstart, architecture diagram and documentation map.
- **Screenshots:** six screens in both app themes replace the three older PNG files. GitHub shows the Day or Night set to match the reader's color mode. They come from the web app on a copied database, with disposable accounts and sample tables. The source dish photo is not shown.
- **Mascot:** `docs/media/readme/bibi.svg` redraws the shape in `apps/client/src/components/Bibi.tsx`.
- **Quickstart:** now loads the three campus catalogs and passes `--database` explicitly. The importer ignores `DATABASE_URL` and writes to `data/bite.db` unless told otherwise.
- **Checked:** all local links and anchors, the six badges, a local light and dark preview, and the migration and import commands on a new temporary database (3 canteens, 1,064 dishes).
- **Not checked:** GitHub's own rendering of the diagram and callout, the quickstart on Linux or macOS, and the test suites (no code change).
