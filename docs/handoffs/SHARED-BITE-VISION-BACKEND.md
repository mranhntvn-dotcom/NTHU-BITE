# SHARED-BITE-VISION-BACKEND Handoff — local recognition and offline training

**Owner:** Codex, backend owner for this sprint  
**AI agent used:** Codex  
**Branch / PR / Issue:** `agent/vision-backend`; direct assignment, no GitHub Issue  
**Date:** 2026-11-12  
**Status:** Ready for Review

**Owner scope / base commit:** shared Vision task; starting commit `902681b`. Leader
committed the first backend slice as `8340c06`. Later changes remain uncommitted as
instructed; sandbox Git metadata is read-only. No push, merge or branch switch.
**Shared changes and approvals:** [DECISIONS A1–A3](../../DECISIONS.md), the
[sprint contract](../features/SHARED-BITE-VISION.md), direct assignment and leader's
2026-11-12 clarification: threshold uses raw model probability, not renormalized confidence.

## Summary (human-readable)

Authenticated food recognition runs entirely in memory. Available catalog dishes
provide names, venue, price and nullable kcal. Missing models return an explicit
503. Filtering never turns a low raw model score into `ok`; displayed scores are
renormalized. No migration, meal logging change or client change.

Separate local ML tools audit photos, extract frozen CPU MobileNetV3-Large
embeddings, train an L2-regularized NumPy softmax head and evaluate held-out days.
Export validates bundle identity, checks ONNX and compares its output to PyTorch
before publishing a complete new directory. No training package is imported by the app.

## Changed files

- `backend/app/modules/vision/{__init__,router,schemas,service}.py`: request/model validation,
  lazy locked loading, preprocessing, head inference, 20/min/account rate limit and catalog lookup.
- `backend/app/main.py`, `backend/requirements.txt`: router mount; pinned NumPy/ONNX Runtime.
- `backend/tests/test_vision.py`: synthetic preprocessing, loading/concurrency, catalog mapping,
  filtering, raw threshold boundary, upload validation and rate tests.
- `ml/bite_vision/{__init__,check_dataset,embed,train_head,evaluate,export}.py`: offline pipeline.
- `ml/requirements-train.txt`, `ml/tests/test_bite_vision.py`: CPU training pins and synthetic tests.
- `Makefile`: `vision-check`, `vision-train` and overrideable local paths.
- `docs/API.md`, this handoff and `docs/handoffs/INDEX.md`: endpoint and integration notes.

## API / schema / shared-contract impact

Adds `POST /api/v1/vision/recognize` exactly through the existing auth/error conventions.
Returns up to three candidates; probabilities are normalized over all eligible dishes
before truncation. Status compares the top eligible dish's raw probability with threshold.
No DB writes, migrations, shared auth changes or model/photo files in source control.
`test_vision_contract.py` belongs to Antigravity and was neither created nor edited here.

## Actual tests and results

- `cd backend && .venv/bin/python -m pytest -q` with adapter below: **491 passed**, one upstream
  Starlette/AnyIO deprecation warning, 120.35s. Final log: `.cache/SHARED-BITE-VISION-BACKEND/backend-full-final.log`.
- `backend/.venv/bin/python -m pytest ml/tests -q`: **16 passed**; no torch or photos required.
- Backend Ruff and `ruff check --config backend/pyproject.toml ml/`: **passed**, 100-char limit.
- `make lint`: **passed**; client ESLint reports 25 warnings, zero errors; client unchanged.
- Synthetic `make vision-check`: **passed**; counts and warning output checked.
- Embed/export `--help`, `make -n vision-train VISION_VERSION=synthetic-preview`, compileall,
  and `git diff --check`: **passed**. `vision-train` itself was **not run**.
- Ordinary backend pytest timed out at TestClient startup (90s). Sandbox denies socketpair
  writes. Full passing runs use `PYTHONPATH` pointing at the ignored test adapter
  `.cache/SHARED-BITE-VISION-BACKEND/test-shim`, which substitutes anonymous-pipe asyncio
  wakeups only. No app or maintained test-framework code is changed. Leader independently
  verified the initial 17 backend tests outside this sandbox.
- `scripts/check_scope.py --owner food --base origin/main`: **failed**, 4,523 paths include
  inherited baseline/other-owner changes. Log: `.cache/SHARED-BITE-VISION-BACKEND/scope-origin-main.log`.
  Separate read-only check against task start `902681b`: **passed**, all paths in direct assignment.
- Manual UI/native, client typecheck, independent contract suite, real model training/export,
  accuracy/rejection/latency measurements: **not run** (no client changes, torch or dataset).

## Known problems / incomplete criteria

- No trained model or real performance claim. Endpoint correctly returns 503 until one is supplied.
- A4 (committing model files) and A5 (TA policy/counting) remain OPEN; owner reviews precede merge.
- Pipeline needs at least **three capture days**, with each dish in training, calibration and test.
  Latest day is test; preceding day calibrates threshold; earlier days train. Two-day collection
  alone cannot support all three independent stages. Correct camera clocks/mtime before embedding.
- Unknown-dish/non-food folders are optional. Without them unknown rejection is `null`, never a
  passing claim. Calibration seeks >=90% accepted known precision and >=80% unknown rejection
  when unknowns exist; no feasible threshold raises an error instead of inventing a result.
- Blur/dark and collection-size checks are review warnings; duplicates/corrupt/empty data fail.
- Author self-review completed. Leader/Antigravity and affected Food/Together owners still review.
- Source metric uses `scripts/source_metrics.py`: at task start Python was 62.68% of nonblank
  lines / 43.81% of bytes; final values are 63.78% / 45.11%. The local report is
  `.cache/SHARED-BITE-VISION-BACKEND/source-metrics-final.json`. TA's definition is unverified;
  these are not grading-compliance claims, and the byte share remains below 50%.

## Integration notes and next agent instructions

1. Leader commits remaining changes; preserve the raw-score fix when integrating sprint branches.
2. Runtime pins: `numpy==2.5.4`, `onnxruntime==1.31.1`; offline pip check confirmed installed.
   Training uses a separate `.local/ml-venv` with `ml/requirements-train.txt` and CPU wheel index.
   **No torch, checkpoint, model or photos were downloaded in this task.**
3. Put photos in `.local/vision-data/<dish_slug>/*.jpg`. Supply `.local/vision-labels.json` as
   an ordered list of `{label, dish_id}` objects using actual available catalog IDs; no invented IDs.
   Labels must be unique safe folder slugs; dish IDs must be unique positive integers.
4. Supply an existing local ImageNet MobileNetV3-Large state-dict checkpoint at
   `.local/mobilenet_v3_large.pth`. Loading uses `weights_only=True`; no automatic weights download.
5. Run `make vision-check`. With the separate CPU environment ready, run
   `make vision-train VISION_VERSION=<release-name>`. Optional
   `VISION_UNKNOWN=.local/vision-unknown` contains `<category>/*.jpg` on calibration/test dates.
   All stages run from the repo root; output defaults to `.local/vision-model`.
6. Use a new `VISION_OUTPUT` directory for each release. Export refuses to overwrite a bundle.
   Set absolute `BITE_VISION_MODEL_DIR` to the complete bundle and restart the backend;
   a successful model is cached once per process. Default runtime path remains
   `backend/models/bite-vision/`. Keep artifacts ignored until A4 is decided.
7. Intermediate embeddings, head provenance and evaluation JSON live under
   `.local/vision-training`. Training rejects missing classes/duplicate bytes. Evaluation and
   export check dataset, checkpoint, label order and head identity to prevent mixing runs.
8. Report top-1/top-3, confusion matrix, per-class results and held-out unknown rejection honestly.
   Recheck actual catalog/venue behavior and latency on the demo laptop and real phones.

## Security/privacy notes

Existing bearer identity supplies the limiter key. Upload bytes/pixels are never persisted,
returned or logged. Pillow validates actual content and decompression limits. Model files
are trusted local operator artifacts; NPZ loading disables pickle. Prices/nutrition always
come from database rows. All data, embeddings and model outputs stay local and git-ignored.

## Prepared PR description

Adds local food recognition with honest model-unavailable errors, catalog-backed candidates,
bounded authenticated uploads and raw-probability rejection. Includes a separate CPU/NumPy
training, day-split evaluation and ONNX export pipeline. No schema or client changes.
Validation: backend/ML pytest and Ruff as recorded above; torch export and device/performance
acceptance await data/environment and owner review. Do not claim the pitch accuracy gate yet.
