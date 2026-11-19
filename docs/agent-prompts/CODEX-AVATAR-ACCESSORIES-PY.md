# Codex task — avatar accessories v1 (Python/server + generated assets)

You are Codex, Python assistant to the lead agent (Claude Code). Leader-approved direct
assignment 2026-11-08. Claude Code edits the client simultaneously in the same tree.

Read `AGENTS.md`, then **`docs/features/SHARED-AVATAR-V2.md` — especially the new section
"Accessories v1" (binding)**, and your previous handoff `docs/handoffs/SHARED-AVATAR-V2-PY.md`.

Rules: do NOT commit/stash/reset/checkout/switch branches/reformat unrelated files/delete files you
did not create; no network or new dependencies (stdlib + Pillow). English everywhere.
Python: `/tmp/bite-table-profile-acceptance-py/bin/python` (or `.venv/bin/python` at the repo
root if it exists). Allowed paths: `scripts/avatar/**`, `scripts/check_character_asset.py`,
`scripts/test_avatar_asset.py`, `apps/client/assets/avatar/**` (generated v2 GLBs, manifest,
icons), `apps/client/src/avatar/icons.generated.ts`, `backend/app/modules/club/avatar_catalog.py`,
`backend/app/modules/club/wardrobe.py`, `backend/app/modules/club/outfits.py`,
`backend/tests/test_avatar_v2.py`, `backend/tests/test_outfits.py`, new
`backend/tests/test_avatar_accessories.py`, `docs/API.md`, `docs/openapi.json`,
`docs/handoffs/SHARED-AVATAR-ACCESSORIES-PY.md`.

Deliver: the six accessories in both GLBs (rigid skin to attachment bones, morph-consistent,
outlines, friendly chibi shapes, readable at 100 px), icons (+ body_male/body_female), catalog +
validation rules, outfit code v3 with v2 backward decoding, asset/geometry tests (each accessory
stays attached across morph extremes and poses), API tests, docs, handoff with real results.
Keep GLBs ≤ 2.5 MB each and deterministic. Run: full backend pytest, asset tests, ruff, double
generation byte-compare, checker on both GLBs. Do not commit. End with a short summary.
