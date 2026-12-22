# SHARED-FINAL-DEMO-INTEGRATION

- **Status** — Review candidate for the final demonstration
- **Assignment** — Direct request to review current GitHub branches, integrate tested changes, and publish a single branch for review
- **Base** — GitHub `main` at `9fed435`
- **Owners** — Food, Social, and affected shared Vision and client component owners

## Changes in the candidate

- Feed applies [PR #5](https://github.com/mranhntvn-dotcom/NTHU-BITE/pull/5) with one breakpoint for both the masonry layout and its 4:3 thumbnail. The full-photo viewer uses the stored image's ratio.
- [Dish UI](https://github.com/mranhntvn-dotcom/NTHU-BITE/commit/fadb3e6bc52de10fd4a96ed96cd32e0972f3b223) enables camera and library recognition through the existing endpoint, shows the dish's catalog data, and lets the user confirm their meal.
- [Hotspot fixes](https://github.com/mranhntvn-dotcom/NTHU-BITE/commit/923f9cd8439b57d7c6059d19ad8b806a36d3ba1f) preserve a valid budget followed by punctuation, keep spice warnings separate from the dish query, allow time for uploading a receipt, and decode Receipt CLI output as UTF-8. The integration keeps the Dish branch's camera permission and cancellation handling on both supported native platforms. Historic hotspot addresses were omitted.
- Local Food commit `bbf4b83` rotates similarly ranked Planner choices using the Taipei date and shows catalog illustrations. The existing price and diet rules still apply. Two Bibi parser regression cases cover the specific budget punctuation and spice inputs.

- [Campus Map](https://github.com/mranhntvn-dotcom/NTHU-BITE/pull/6) is included after the leader approved its integration and requested the map fix. The map loads the selected canteen only, retries failed requests, and identifies pins missing from the active catalog. Canteen pins have separate touch targets that stay clear of the mobile zoom controls. The original Feed and Campus Map PR commits are part of the candidate history.

## Preview and contracts

No database migration, server API schema, dependencies, provider defaults, or private image access rules changed. The local preview imports the tracked campus catalogs into a new SQLite database and loads the existing ONNX bundle from the ignored `.local` directory. Only one of the four prototype classes is mapped to a verified catalog dish. Model artifacts, photos, credentials, and databases are excluded from the branch. Model redistribution and TA confirmation remain pending under decisions A4 and A5.

Receipt and external Bibi provider traffic were disabled in the preview. The existing Receipt implementation can be enabled independently when the approved provider and demo account are configured.

## Verification

- The prior run passed 808 backend tests. The map update changes client code and documentation. The 158 client tests, TypeScript, and Expo web export passed. ESLint had zero errors and 26 pre-existing warnings. Rechecked 38 Vision/Receipt backend tests.
- Edge at 1366 px received only the two requests for the selected canteen. An injected failure displayed a retry button, which recovered the count. At 390 px, tapping Shuimu loaded its summary, applied the menu filter, and left zoom and reset usable without page overflow.
- Edge loaded the live loopback preview, recognized the held-out croquette photo as catalog dish 2098, and recorded the confirmed dish in a synthetic account's private journal. The local API returned `unsure` for an unmapped class, required authorization, and returned 503 when Receipt was disabled.
- The 16-step Day/Night browser journey passed against disposable FastAPI and SQLite at 320, 390, and 1280 CSS px. The harness used Edge and dismissed onboarding through the displayed Skip controls. LAN and native devices are separate checks.
- The single-owner scope check flags the Social and shared paths in this cross-feature integration. The project leader authorized the scope and an exception to the teammate review process for this release.
- Physical camera, native devices, hotspot LAN, and live provider calls were not run for this integration.
