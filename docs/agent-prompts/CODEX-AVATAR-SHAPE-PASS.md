# Codex task — avatar shape pass (findings from the lead's visual review)

You are Codex, Python assistant to the lead (Claude Code). Leader-approved, 2026-11-08.
Claude Code owns the client and the review renderer; you own the generator and catalog.

## Read first
`AGENTS.md`; `docs/features/SHARED-AVATAR-V2.md` (incl. "Accessories v1"); your handoffs
`docs/handoffs/SHARED-AVATAR-V2-PY.md` and `SHARED-AVATAR-ACCESSORIES-PY.md`.

## New review tool (owned by Claude Code — use it, do not edit it)
`scripts/avatar_review/` renders the real GLBs with the real backend catalog, no GPU:
```
.venv/bin/python scripts/avatar_review/sheet.py --out .cache/avatar-review --size 140
.venv/bin/python -m pytest scripts/test_avatar_review.py -q
```
Inspect `.cache/avatar-review/sheet-male.png` and `sheet-female.png` before and after.

## Findings to fix (in the generator / catalog only)
1. **Body sliders are barely visible.** `width` 0↔100, `head` 0↔100 and `proportions` 0↔100 look
   almost identical in the sheet. Make each clearly readable at 140 px while staying chibi and
   keeping every garment/accessory attached and non-clipping. Targets at a fixed framing:
   width 100 silhouette ≥ 25 % wider than width 0 at the shoulders; head 100 head diameter ≥ 25 %
   larger than head 0; proportions 100 legs ≥ 20 % longer than 0. Extend your geometric tests.
2. **Female and male bodies are nearly identical.** Give the female base a clearly different but
   respectful silhouette (narrower shoulders, defined waist, slightly wider hips, softer jaw,
   longer lashes on face textures) and the male base broader shoulders and a squarer jaw.
   Clothes must still fit both without clipping.
3. **Default hair per body type:** catalog/body-type default hair `short` for male, `bob` for
   female; server defaults and v1→v2 conversion stay male/short. Expose it as
   `body_types[i].default_hair` so the client can switch hair when the body type changes.
4. **Boba is nearly invisible** — make the cup ~1.6× larger, held upright and in front of the
   hand, with a visible straw and lid. **Backpack** should read from the 3/4 view (bulkier pack,
   visible straps over the shoulders).
5. Keep determinism, ≤ 2.5 MB per GLB, outlines, all names/contract stable.

## Rules
Same as before: no commit/stash/reset/checkout/branch switch, no deleting others' files, no new
dependencies, English only, allowed paths = generator (`scripts/avatar/**`), asset checks/tests,
generated assets + `icons.generated.ts`, `backend/app/modules/club/avatar_catalog.py` (+ tests),
`docs/API.md`, `docs/openapi.json`, new handoff `docs/handoffs/SHARED-AVATAR-SHAPE-PASS-PY.md`.
Python: `.venv/bin/python` (repo root). Run full backend pytest, asset tests, review tests,
ruff, determinism; save before/after sheets under `.cache/avatar-review/`. Do not commit.
