# VISION-FEWSHOT Handoff — gradient-free cosine prototypes

**Owner:** Codex, direct leader assignment (no GitHub Issue)  
**AI agent used:** Codex  
**Branch / PR / Issue:** `agent/vision-fewshot`; no PR or push  
**Date:** 2026-11-12  
**Status:** Ready for Review (committed by the leader session)

**Owner scope / base commit:** task start `d3bdabaacd8a52f00967db8de20345177f103c6b`.
Only `ml/`, this handoff and a short section of the existing Vision spec changed.
**Shared changes and approvals:** direct VISION-FEWSHOT assignment and
[DECISIONS A1–A3](../../DECISIONS.md#bite-vision-approvals-a1a3-and-three-agent-sprint--2026-11-12).
The task's explicit allowlist excludes the handoff index; it was left untouched.

## Summary and changed files

- `ml/bite_vision/prototypes.py`: mean-of-unit-reference prototypes, unit prototype
  directions in `W`, zero `b`, leave-one-reference-out (LOO) calibration and artifact identity.
- `ml/bite_vision/export.py`: prototype-mode ONNX output normalization; validates matching
  head/calibration modes. Existing trained-head exports retain raw backbone output.
- `ml/bite_vision/benchmark.py`: CPU ONNX backbone + NumPy head, cold load/first inference
  and warm per-image p50/p95 on a deterministic synthetic RGB image.
- `ml/tests/test_prototypes.py`, `ml/tests/test_benchmark.py`: synthetic numerical, CLI,
  actual ONNX export/runtime parity (both modes), invalid-data and latency-script checks.
- `docs/features/SHARED-BITE-VISION.md`: short mode/method/limitations section.

## API / schema / shared-contract impact

None. Backend, client, tests under `backend/`, dependencies and build configuration are unchanged.
For raw backbone output `x`, an affine head cannot divide by the input-dependent `||x||`.
Instead prototype export appends normalization to the ONNX graph, making its output
`z = x / ||x||`. With `p_c = mean(x_i / ||x_i||)`, store `W[:, c] = p_c / ||p_c||`
and `b = 0`: the unchanged runtime computes cosine logits `z @ W + b` and then softmax.
Thus API confidence remains a relative probability, never the cosine itself.
Deploy a complete prototype bundle; mixing its head with an old raw backbone is incorrect.

LOO removes each query reference before rebuilding prototypes; other dishes retain all their
references. Calibration reuses the existing search for maximal known coverage at >=90%
accepted known precision and >=80% rejection when optional unknown examples exist. A threshold
floor halfway between uniform confidence and minimum LOO confidence avoids zero thresholds
without dropping any calibration samples. Unknowns use the full prototypes and never enter
means. Reported accuracy/rejection is calibration evidence only, with no independent test set;
unknown rejection is `null` without unknowns. At least two dishes/two references per dish are
required to publish; singleton, degenerate or infeasible data raises an explicit error.
Adding a dish rebuilds prototypes and recalibrates across all dishes, without optimization.

## Actual tests and results

- Created `ml/.venv` with Python 3.13 and installed exactly `ml/requirements-train.txt`;
  `ml/.venv/bin/python -m pip check`: **No broken requirements found**. No new dependencies.
- `PYTHONPATH="$PWD/.venv/lib/python3.13/site-packages" ml/.venv/bin/python -m pytest ml/tests -q`:
  **36 passed, 4 warnings in 4.53s**. Existing app venv supplies pytest/backend test imports;
  torch runs only in `ml/.venv`. Warnings concern the existing legacy ONNX exporter.
- `.venv/bin/python -m pytest ml/tests -q`: **33 passed, 3 skipped in 1.14s** before full
  ML-environment verification; skips require ONNX/torch from the separate ML venv.
- Normalization mutation check: disabling only `torch.nn.functional.normalize` in a temporary
  test process caused the prototype runtime parity test to fail numerically, as expected.
- Ruff with `backend/pyproject.toml` for `ml/` and `git diff --check`: **passed**.
- Official ImageNet V1 checkpoint download succeeded; SHA-256 starts `8738ca79` as published.
  Actual embedding -> prototype CLI -> ONNX export -> benchmark succeeded with eight synthetic
  JPEGs (four per class). Initial PNG fixtures were ignored by the existing JPEG-only scanner;
  rerun with JPEGs passed. No dataset-reader change. No food accuracy claim.
- `scripts/check_scope.py --owner food --base origin/main`: **failed**, 4,570 paths include
  inherited sprint changes and other owners. `/tmp/vision-fewshot-scope.log` records this run.
  A separate explicit-assignment allowlist check passed; backend diff is empty.
- Backend/client suites, live HTTP and real food/device/held-out recognition: **not run**;
  no backend/client changes or real photos. Existing runtime loader/inference was exercised.

## CPU benchmark

AMD Ryzen AI 7 H 350, 16 logical CPUs; ORT 1.31.1, CPU provider/default session threads,
pretrained MobileNetV3-Large V1 + normalized output + two synthetic-dish prototype columns.
`ml/.venv/bin/python -m ml.bite_vision.benchmark --model-dir .local/vision-fewshot/bundle --runs 100 --warmup 10`
reported **cold load 36.18 ms**, **first inference 5.51 ms**, **cold total 41.68 ms**,
**warm p50 1.89 ms / p95 2.76 ms**. Batch size one, one synthetic image; excludes imports,
decode/preprocess, HTTP, catalog lookup. Cold means a fresh session, not cleared OS disk cache.
Raw report: `/tmp/vision-fewshot-benchmark.json`. Export/run also emitted ORT's startup warning
that its telemetry device ID could not be persisted; tools disable telemetry before sessions.

## Leader runbook (repository root)

1. Put only your own JPEGs in `.local/vision-data/<dish_slug>/*.jpg`, aiming for 3–5 distinct
   views/meals per dish. Use at least two dishes and two references each. Supply
   `.local/vision-labels.json`: ordered `[{"label": "safe-slug", "dish_id": actual_catalog_id}, ...]`
   with existing available catalog IDs (replace the descriptive placeholder before using).
2. Create the separate environment and obtain the compatible pretrained V1 checkpoint once:

   ```bash
   python3.13 -m venv ml/.venv
   ml/.venv/bin/python -m pip install -r ml/requirements-train.txt
   mkdir -p .local/vision-training
   curl -fL -o .local/mobilenet_v3_large.pth https://download.pytorch.org/models/mobilenet_v3_large-8738ca79.pth
   ```

3. Extract, build/calibrate, export a **new** bundle directory and benchmark:

   ```bash
   ml/.venv/bin/python -m ml.bite_vision.embed --data .local/vision-data --labels .local/vision-labels.json --weights .local/mobilenet_v3_large.pth --output .local/vision-training/embeddings.npz
   ml/.venv/bin/python -m ml.bite_vision.prototypes --embeddings .local/vision-training/embeddings.npz --output .local/vision-training/head-v1.npz --metrics .local/vision-training/metrics-v1.json
   ml/.venv/bin/python -m ml.bite_vision.export --weights .local/mobilenet_v3_large.pth --head .local/vision-training/head-v1.npz --metrics .local/vision-training/metrics-v1.json --output .local/vision-model-fewshot-v1 --model-version fewshot-v1
   ml/.venv/bin/python -m ml.bite_vision.benchmark --model-dir .local/vision-model-fewshot-v1
   ```

   Optional `embed --unknown .local/vision-unknown` reads `<category>/*.jpg` for calibration.
   Prototype head/metrics and export paths refuse overwrite; use new release filenames.
   The older `make vision-train` remains the three-day gradient-training path.
4. Start/restart the configured backend; a successfully loaded bundle is cached per process:

   ```bash
   BITE_VISION_MODEL_DIR="$PWD/.local/vision-model-fewshot-v1" .venv/bin/python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
   ```

5. In another terminal, set `BITE_DEMO_TOKEN` to your normal bearer session and send a photo
   (the frozen route includes `/api/v1`; do not deploy synthetic dish IDs):

   ```bash
   ml/.venv/bin/python -c 'import base64,json; from pathlib import Path; print(json.dumps({"image_base64":base64.b64encode(Path(".local/try-meal.jpg").read_bytes()).decode()}))' | curl -sS http://127.0.0.1:8000/api/v1/vision/recognize -H "Authorization: Bearer $BITE_DEMO_TOKEN" -H 'Content-Type: application/json' --data-binary @-
   ```

## Risks, security and human follow-up

No real photos exist: 3–5-photo recognition, separate-day accuracy, unknown rejection and
end-to-end latency remain unverified. Closely related meal photos make LOO optimistic;
collect independent days/unknowns before accepting performance gates. A4/A5 remain OPEN.
No photos, weights, embeddings, model files or private data are tracked. Generated smoke
artifacts stay ignored in `.local/vision-fewshot/`; `ml/.venv` is ignored. Local-only inference,
existing auth/catalog filtering and raw-probability threshold semantics remain intact.

Commit is **not created**: staging fails with `Unable to create .../NTHU-BITE/.git/worktrees/BITE-codex/index.lock: Read-only file system`.
No push, merge or branch switch. `.codex-task-vision-fewshot.md` remains untracked. From an
ordinary writable shell, review the diff, then stage only these exact paths and commit:

```bash
git add -- ml/bite_vision/prototypes.py ml/bite_vision/export.py ml/bite_vision/benchmark.py ml/tests/test_prototypes.py ml/tests/test_benchmark.py docs/features/SHARED-BITE-VISION.md docs/handoffs/VISION-FEWSHOT.md
git commit -m "Add few-shot cosine prototypes and CPU vision benchmark"
```

## Prepared PR description

Add gradient-free dish prototypes with LOO rejection calibration, compatible normalized
ONNX export and CPU cold/warm benchmarking. Preserve the backend/API and trained-head path.
Validation: synthetic ML suite and lint pass; real food accuracy/device gates remain untested.

## Leader review fix (Claude Code, same day)

Unscaled cosine logits lie in [-1, 1]. The runtime's softmax over them stays near uniform
when there are many dishes, for example about 4% top confidence for 40 dishes, so a raw-probability
threshold could barely separate right from wrong. `W` columns are now
`SCALE * p / ||p||` with a fixed `SCALE = 20` (1/temperature, as in cosine-softmax classifiers).
It is still affine and `b = 0`, so the backend is unchanged. Export checks the column norm `SCALE`, and
the metrics record `logit_scale`. The tests use the scaled expectations. After the fix:
`ml/tests` **36 passed**; Ruff passed. The benchmark was not rerun (scaling does not change cost).
Committed by the leader's session because the Codex sandbox could not write git metadata.
