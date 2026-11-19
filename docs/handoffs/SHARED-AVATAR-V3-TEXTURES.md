# SHARED-AVATAR-V3-TEXTURES Handoff — procedural avatar textures

**Owner:** Shared avatar; Codex texture-only assignment.  
**AI agent used:** Codex.  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; no PR or GitHub Issue created.  
**Date:** 2026-11-10.  
**Status:** Ready for Review; final GLB/render integration remains with the avatar pipeline owner.

**Owner scope / base commit:** Only the four allowed path groups in the task; starting HEAD
`46b1f797614ab04d966f4d207de28013ec5ea970`. The workspace already contained extensive unrelated
changes. No commit, stash, reset, checkout, branch switch, push, download or dependency installation.

**Shared changes and approval links:** The leader-approved direct assignment in
[CODEX-AVATAR-V3-TEXTURES.md](../agent-prompts/CODEX-AVATAR-V3-TEXTURES.md), explicitly invoked by
the user, authorizes the files below. Existing pipeline files were read only.

## Summary (human-readable)

Implemented original, deterministic Python/Pillow texture generation using the team's
`Refs/New1.png` and `Refs/New2.png` face panels as visual references:

- Four expressions (`smile`, `happy`, `calm`, `wink`) with round and lash eye styles.
- Separate greyscale iris and transparent face-ink layers using the specified UV positions.
  Highlights share the same lighting direction on both eyes; the wink's open eye is image left.
  Face and iris are drawn at 4x, downsampled with LANCZOS and alpha-thresholded at >110.
- Opaque grey hair multiplier with a feathered fourteen-wave shine band, lighter crown,
  darker tips and matching first/last columns for horizontal wrapping.
- White collegiate block `NTHU` print with a thin transparent inline, centred on transparency.
  Other text uses Pillow's built-in font; empty text produces a transparent image.
- Opaque grey/white tie multiplier with five pairs of 45-degree stripes along its height.
- A CLI exports every face/iris layer, the three other textures and a labelled contact sheet.

## Changed files

- `scripts/avatar/textures.py` — the four requested public functions and contact-sheet CLI.
- `scripts/avatar/test_textures.py` — 46 pytest cases for the texture contract and CLI.
- `.cache/avatar-v3-textures/` — 16 face-layer PNGs, `hair.png`, `print.png`, `tie.png`,
  `contact-sheet.png` and the scope-check report. These are local review artifacts.
- `docs/handoffs/SHARED-AVATAR-V3-TEXTURES.md` — this handoff and proposed PR description.

## API / schema / shared-contract impact

No app API, database, authentication, navigation, design token or build configuration changes.
The Python module implements the function signatures, defaults and tuple order from the task.
No migration or new dependency is required. Runtime checked with Python 3.13 and Pillow 12.3.0.

## Actual tests and results

- Initial test-first run: stopped at the expected `ModuleNotFoundError: No module named 'textures'`
  before implementation.
- `.venv/bin/python -m pytest scripts/avatar/test_textures.py -q` — **46 passed in 6.68s**,
  with no warnings after updating deprecated Pillow calls in the tests. The environment set
  `PYTHONDONTWRITEBYTECODE=1` and `PYTEST_ADDOPTS='-p no:cacheprovider'` to prevent writes outside
  the allowed paths.
- `.venv/bin/ruff check --no-cache scripts/avatar/textures.py scripts/avatar/test_textures.py`
  — **passed** (`All checks passed!`).
- `.venv/bin/python scripts/avatar/textures.py --sheet .cache/avatar-v3-textures` — **passed**;
  generated all 20 PNGs. Bytecode writes were disabled.
- Opened the generated `contact-sheet.png` and compared it visually with both supplied boards:
  vertical open eyes, consistent highlights, pink cheeks, the requested expression states,
  lashes on closed eyes, hair shine, block lettering and diagonal stripes are visible.
  Previews use skin `#FFE2CF` and iris tint `#3A2622`.
- `.venv/bin/python scripts/check_scope.py --owner social --base origin/main` with the three
  exact approved source/handoff paths supplied via `--approved-shared` — **failed (exit 1)**.
  It inspected 4,799 paths and reported 4,766 blocked paths across the existing mixed workspace
  and branch history. The full report is `.cache/avatar-v3-textures/scope-check.txt`.
  This is not a passing branch scope gate; no policy or base was changed to suppress it.
- **Not run:** backend/API suite, TypeScript typecheck/lint, app/browser/device tests or GLB
  rendering. This task changes only the standalone texture tooling, its tests and this handoff.

Tests cover RGBA dimensions/defaults, byte determinism, binary alpha, iris greyscale and gradient,
fixed eye layout, expression-specific iris presence, highlight-only layer overlap, directional
highlights, approximate smile symmetry, closed-eye arcs/lashes, cheek/mouth colours, hair seam,
tone profile and fourteen shine waves, print centring/colour/custom text, diagonal tie bands,
invalid face arguments and all exported CLI artifacts.

## Known problems / incomplete criteria

No unmet texture-delivery criteria identified. The contact-sheet review is a flat 2D check;
actual UV placement, head curvature, material multiplication and alpha testing on the rebuilt
GLB still need validation by the pipeline owner. The branch-wide scope check remains red.

## Integration notes and next agent instructions

- Import `face_image`, `hair_texture`, `print_image` and `tie_texture` from
  `scripts/avatar/textures.py`; every function returns a Pillow `RGBA` image.
- Composite the tinted `iris` beneath the `face` layer. Only iris RGB is multiplied by eye
  colour; keep the white highlights and the face's mouth/blush/line colours untinted.
- Texture v=0 is the image top. Hair is seamless in u; use the requested texture orientation
  when binding the head and hair UVs.
- The `face` alpha threshold is already baked; do not introduce semi-transparent alpha during
  texture export. The review sheet intentionally resizes previews for display.
- Generated review artifacts can be recreated using the CLI command above. No client or GLB
  files were regenerated by this task.
- Review/integrate only these task files; preserve the other agent's concurrent pipeline work.

## Security/privacy notes

Local procedural art only. No private photos, location data, credentials, external services,
network requests, runtime endpoints or authorization changes. The two supplied concept boards
are references; no pixels were extracted from them for the generated textures.

## Prepared PR description

**Title:** Add deterministic avatar v3 face and garment textures

Adds Pillow-only face/iris decals for four expressions and two eye styles, a seamless hair
multiplier, an inline campus wordmark and striped tie texture. A local CLI exports the textures
and a skin/eye-tinted contact sheet for pipeline review.

Validation: 46 pytest cases pass, scoped Ruff passes, and the generated sheet was visually
inspected. No API/database changes or new dependencies. GLB integration remains separate.
The branch-wide scope gate fails on existing mixed-task changes; its report is retained for
review. No commit or push was made.
