# AVATAR-ICONS-ITEM-ONLY Handoff

**Owner** Codex, direct leader assignment on 2026-11-20  
**Branch and base** `feature/avatar-icons`, `origin/main` at `f4c243d`  
**Status** Script ready for review. Asset generation is blocked in the sandbox.

## Summary

`scripts/avatar/render_icons.mjs` isolates each item's catalog meshes in the GLB's Idle pose and uses the catalog tint rules. An eye-level orthographic view at about 37° fits the posed bounds with 10% padding on each end of the longest dimension. The item renders are transparent. Pillow checks for 256 × 256 pixels, visible uncropped content, and a 40 KiB maximum before the script publishes the PNGs and Metro imports. It tries lossless optimization first and uses an indexed palette if an item PNG exceeds the limit.

The plan covers 30 wardrobe items and three accessories previously represented by fallback icons. The rapier uses the girl GLB to match the Lightning Knight preset. The script keeps the 27 existing face and hair PNGs and uses the original head preview if one needs to be generated.

The renderer and this handoff are the two changes. The run exited before writing any PNGs or the Metro map. The render uses existing local assets and dependencies. It requires no API, database, migration, or private data.

## Catalog swatches

These choices are ready for visual review at 64 px on both Studio themes.

| Item ID | Swatch ID |
| --- | --- |
| `tee` | `terracotta` |
| `shirt` | `sky` |
| `hoodie` | `purple` |
| `stripe_knit` | `tomato` |
| `cardigan` | `lilac` |
| `tie` | `golden` |
| `blazer` | `golden` |
| `varsity` | `tomato` |
| `pleated_skirt` | `pink` |
| `ruffle_skirt` | `lilac` |
| `wide_pants` | `denim` |
| `straight_pants` | `sand` |
| `cargo_pants` | `sand` |
| `shorts` | `denim` |
| `starry_dress` | `purple` |
| `tights` | `black` |
| `leg_warmers` | `pink` |
| `tights_warmers` | `black` |
| `sneakers` | `purple` |
| `high_tops` | `purple` |
| `boots` | `brown` |
| `loafers` | `brown` |
| `sorcerer_coat` | `navy` |
| `curse_robe` | `white` |
| `vessel_jacket` | `navy` |
| `black_coat` | `black` |
| `white_knight_dress` | `white` |
| `knight_socks` | `white` |
| `knight_boots` | `white` |
| `swordsman_boots` | `black` |
| `blindfold` | `black` |
| `black_sword` | `black` |
| `rapier` | `silver` |

## Checks run

- `node --check scripts/avatar/render_icons.mjs` and `node scripts/avatar/render_icons.mjs --plan` passed. A scratch check verified 33 item plans, including the tie by itself, both tights-and-warmer meshes, sneakers, the rapier, and the hoodie tints. All 27 head plans matched the baseline.
- `node scripts/avatar/render_icons.mjs` stopped at Chromium launch with `Operation not permitted` in `sandbox_host_linux.cc`.
- Client `npm test` with the repo `.venv/bin` on `PATH` passed 24 of 25 test files. The localhost HTTP round-trip in `tests/api.test.mjs` failed with `listen EPERM` on `127.0.0.1`. A direct run identified that single failing case.
- The published-icon test passed on its own against the existing PNGs. The generated images' size, transparency, framing, and 64 px appearance remain unverified.
- The scope checker against `origin/main` flagged the supplied untracked assignment prompt. The worktree diff contains only the renderer and this handoff as task changes.
- Backend tests, client typecheck/lint, and manual Studio checks were skipped for this asset script change.

## Finish outside the sandbox

Run `node scripts/avatar/render_icons.mjs` in the repo with `.venv` and client Playwright available. It writes `apps/client/assets/avatar/icons/item_*.png`, updates `apps/client/src/avatar/icons.generated.ts`, and creates `.cache/avatar-icons-item-only/contact-sheet.png`. The contact sheet is pending. Its four-column grid shows each item at 64 px on the day and night Studio surfaces. Review it for cropped or empty objects, colour readability, and both shoes in each pair, then rerun the client suite with `.venv/bin` on `PATH`.
