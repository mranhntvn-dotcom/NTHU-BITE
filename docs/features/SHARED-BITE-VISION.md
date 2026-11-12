# BITE Vision: on-device food recognition

Date: 2026-11-11. Direct leader request; no GitHub Issue yet.
Task reference: SHARED-BITE-VISION. Status: **PROPOSED**. Nothing is implemented.
Approvals in [section 4](#4-prerequisites) are required before any code or dependency change.

## In short

- **What:** take a photo of your food, and the app says which NTHU dish it is, with price
  and calories, in under a second.
- **How:** a ready-made image model turns the photo into numbers; a small Python model that
  we train on our own photos picks the dish. Calories and prices come from our food catalog,
  never from the AI.
- **Data:** about 30 photos per dish, **spread over at least 3 meals on 2 or more days**
  ([photo guide](../vision/PHOTO_GUIDE.md)).
- **Cost:** free, offline, runs on the team laptop without a GPU.
- **Order of work:**
  1. Leader collects Shuimu canteen menu data and sends it to the Food owner.
  2. Food owner adds it to the catalog, Discover and filters, then pushes.
  3. Leader merges the three members' branches into one base.
  3. Build BITE Vision on that base, while the other two members finish their features.

## Team plan

| When | Leader | Other two members |
|---|---|---|
| 11-12 | Collect the full **Shuimu (水木餐廳)** menu (dish names, prices, menu-board photos) and send it to the Food owner. Start dish photos. | **Food owner:** add Shuimu to the catalog, Discover and filters, then push. **Social owner:** push latest work. |
| After both pushes | **Merge all branches into one base branch.** Run `make test` and fix conflicts with each owner. | Review the merge of their own area; confirm their feature still works |
| 11-13 onward | Develop BITE Vision on the base, with the AI agent | Finish and polish their assigned features on the base (Issues from the leader) |
| Every meal | Everyone photographs the dishes on the list | Same |

The first 10 dishes should come from **Shuimu**, because its catalog data is collected first.
Recognition is only useful when every recognized dish has a real catalog row with price and kcal.

## 1. Goal and demo moment

Point the phone at an NTHU dish and, in under a second, see the dish name, calories,
price and venue, with three choices to confirm. One tap logs the meal, stamps the Food
Passport, updates the streak and notifies the meal partner.

Pitch line: *"The team collected the data and trained the model itself. It reaches N% on
M NTHU dishes and runs fully on our own machine, with no cloud and no cost."* Use only
the measured numbers.

Why this feature:
- "AI Calories Cam" is already in the proposal's Good-to-have list.
- It is mostly Python, so it adds to the GitHub language share (Python is about 54% today).
- It feeds the existing Planner nutrition, Food Passport, streak and Together features.

## 2. Scope

| Stage | In scope | Out of scope |
|---|---|---|
| **Pitch teaser** (by 2026-11-24, only if the go/no-go gate passes) | About 10 dishes, recognition endpoint, top-3 confirm screen, nutrition read from the catalog | Passport/streak wiring, portion size |
| **Final** (by 2026-12-27) | About 25 dishes, an "I'm not sure" answer, meal log, Passport stamp, streak, partner notification, evaluation report | Mixed plates with several dishes, estimating portion size or grams, cloud APIs |

Calories never come from the model. The model returns a catalog `dish_id`; kcal and
protein come from `DishNutrition` in the food catalog, with its recorded provenance.

## 3. Approach (transfer learning, CPU only)

The development machine has no NVIDIA GPU: 16 CPU cores and 29 GB RAM. Training from
scratch is therefore out. The plan is:

1. **Frozen backbone.** Use a pretrained MobileNetV3-Large from torchvision on ImageNet;
   EfficientNet-B0 is the fallback if accuracy is low. It turns each 224×224 photo into
   a feature vector (an embedding).
2. **Python head.** Train a softmax classifier on the embeddings, written in NumPy.
   It trains in minutes on CPU and needs about 30–50 photos per dish.
3. **Unknown rejection.** If the top score is below a calibrated threshold, answer
   "Not sure" and offer manual search, rather than guess.
4. **Export.** The backbone is exported once to ONNX. The head is saved as a small
   `.npz` file plus a label map. Adding a dish retrains only the head.

```text
phone camera (existing CameraCapture)
  → POST /vision/recognize  (image ≤ 5 MB, existing image_policy)
  → Pillow: decode, EXIF-rotate, center-crop, 224×224
  → onnxruntime: backbone → embedding
  → NumPy head → top-3 + confidence
  → map label → catalog dish_id → name, venue, price, kcal (from the database)
  → client confirm sheet → existing meal-log flow → Passport / streak
```

### Few-shot prototype mode (direct leader assignment, 2026-11-12)

For the two-person collection plan, `ml.bite_vision.prototypes` offers a gradient-free
alternative to the trained softmax head. Aim for **3–5 diverse reference photos per dish**;
recognition at that count is a target, not verified accuracy. Use the existing label map
and embedding extractor. At least two catalog dishes and two photos per dish are required
to publish a calibrated bundle; no three-day split is required for this mode.

For each dish, compute `p = mean(x / ||x||)` over its references. Store its unit direction
times a fixed scale `s = 20` (1/temperature) as a column of `W` and set `b = 0`. Prototype export includes L2 normalization in the ONNX
backbone: `z = x / ||x||`, so the unchanged runtime's `z @ W + b` gives scaled cosine logits. Without the scale, softmax over cosines in [-1, 1] stays near
uniform for many dishes (about 4% top confidence for 40), and the threshold cannot separate.
The runtime applies softmax to these logits; returned confidences are relative probabilities,
not cosine values. An affine head alone cannot normalize arbitrary raw embeddings.
Deploy the entire exported bundle, never a prototype head with an older raw backbone.
The existing trained-head export continues to emit raw backbone embeddings.

Calibration leaves each known reference out, rebuilds prototypes from the remaining
references, and scores the excluded image. The existing threshold search maximizes known
coverage at >=90% accepted precision and, when optional unknown images exist, >=80% unknown
rejection. A lower bound halfway between uniform confidence (`1 / dish_count`) and the
lowest LOO confidence avoids a zero threshold when every prediction is correct. Unknown
images are scored against the full reference prototypes and never enter their means.
Missing classes, degenerate vectors, singleton dishes or infeasible calibration fail explicitly.
Reported metrics describe calibration only; unknown rejection is `null` without unknown images.
They do not establish separate-day accuracy or open-set safety. Adding a dish rebuilds
the head, calibration and bundle without gradient training. See the
[commands and benchmark limitations](../handoffs/VISION-FEWSHOT.md).

### Planned locations (to confirm in the ownership review)

| Path | Contents |
|---|---|
| `ml/bite_vision/` | Training code: dataset check, augmentation, split, embed, train head, evaluate, export. Not imported by the app. |
| `ml/requirements-train.txt` | torch, torchvision, onnx (training environment only) |
| `backend/app/modules/vision/` | Router, service, model loader, schemas |
| `backend/models/bite-vision/` | `backbone.onnx` (~20 MB), `head.npz`, `labels.json`, `metrics.json` |
| `backend/tests/test_vision.py` | API, validation, rejection and mapping tests |
| `apps/client/src/api/vision.ts`, a confirm-sheet component | Client call and UI |
| `.local/vision-data/<dish_slug>/*.jpg` | Photos; git-ignored and never committed |

### Proposed API (shared contract; needs approval)

`POST /vision/recognize`, authenticated and rate-limited:

```json
// request
{ "image_base64": "<jpeg/png/webp>", "venue_id": "optional hint" }
// response
{ "status": "ok | unsure",
  "candidates": [ { "dish_id": "…", "name": "…", "venue": "…", "price_twd": 95,
                    "kcal": 650, "confidence": 0.91 } ],
  "model_version": "bite-vision-2026-11-17" }
```

The image is processed in memory and never stored. Logging the meal uses the existing
endpoint, with `source: "vision"` added only if the schema owner approves it.

### Sprint contract v1 (approved 2026-11-12, frozen until 11-17)

Exact rules that the backend and the test author both follow. Changing them needs the leader.

- **Route:** `POST /api/v1/vision/recognize`, mounted in `app/main.py`; requires the normal
  bearer session (`current_user`). No session: **401**.
- **Body:** `{"image_base64": str, "venue_id": int | null}`. A `data:image/...;base64,` prefix
  is accepted. Unknown fields: **422**.
- **Limits:** base64 longer than `MAX_IMAGE_BASE64_CHARS` or decoded bytes over
  `MAX_IMAGE_BYTES` (`app/core/image_policy.py`): **413**. Bad base64 or bytes that Pillow
  cannot open as JPEG/PNG/WebP: **422**. More than **20 requests per minute per user**: **429**.
- **No model loaded** (missing files in `BITE_VISION_MODEL_DIR`, default
  `backend/models/bite-vision/`): **503** with message `Food recognition is not available yet.`
- **Errors** use the existing shape `{"error": {"code", "message"}}` from `app/core/errors.py`.
- **200 response:** `{"status": "ok" | "unsure", "candidates": [...], "model_version": str}`.
  - Up to 3 candidates, sorted by `confidence` (0–1) descending.
  - Each candidate: `dish_id` (int), `name`, `venue` (canteen name), `price_twd` (int),
    `kcal` (int or null). Name, venue, price and kcal always come from the database row,
    never from the model.
  - Dish ids that are missing or `available = false` are dropped, and the remaining scores
    are renormalized. With `venue_id`, only that canteen's dishes remain. No candidate left:
    `status = "unsure"` with an empty list.
  - `status` is `"ok"` only when the top candidate's **raw model probability** (before
    renormalization) is at least the recognizer's `threshold`. Renormalization changes the shown
    `confidence` only; it must never turn a low-confidence guess into `"ok"`.
    (Clarified 2026-11-12 after the contract test run.)
- **Privacy:** the image is decoded in memory and never written to disk or logged.
- **Test seam:** `app.modules.vision.service.get_recognizer` is a FastAPI dependency. Tests
  override it with any object that has `model_version: str`, `threshold: float` and
  `predict(image: PIL.Image.Image) -> list[tuple[int, float]]` (dish id, probability).

## 4. Prerequisites

### Approvals (before coding)

| # | Item | Who | Why |
|---|---|---|---|
| A1 | Add `onnxruntime` (and NumPy, which it pulls in) to `backend/requirements.txt` | Leader | `AGENTS.md`: a large dependency needs approval |
| A2 | Separate training environment with `torch`, `torchvision` and `onnx` (not in the app) | Leader | Large, CPU-only build |
| A3 | New shared module `vision` and the API contract in section 3 | All three owners | Impact-Based Approval for a shared API |
| A4 | Whether to commit the model files (~20 MB) or regenerate them with `make vision-train` | Leader | Repository size |
| A5 | TA confirms that ML code and an external pretrained model are allowed and count | Leader asks TA | Course rules |

### Data

- At least **30 usable photos per dish** for the teaser, and 50 for the final, following
  [the photo guide](../vision/PHOTO_GUIDE.md).
- Every recognizable dish must exist in the food catalog with a real price and
  `DishNutrition` (kcal, protein) and a provenance note. Recognition without catalog data
  is useless.
- No people's faces, student IDs or screens in the photos. Photos stay in `.local/`.

### Machine and software

- Python 3.13 environment for the app (exists). A training environment with the
  CPU build of torch, about 2 GB on disk; the drive has 521 GB free.
- One-time download of the pretrained weights (free, about 20 MB). After that,
  everything runs offline.
- Phones for testing: at least one Android and one iPhone, if the team has them.

### People

| Role | Responsibility |
|---|---|
| Data lead (one person) | Dish list, photo schedule, checks each person's folder |
| All three members | Take photos at every meal for 2 weeks |
| Food owner | Catalog rows: price, kcal, protein, provenance |
| Together owner | Passport, streak and partner notification wiring (final stage) |
| AI agent (Claude) | Pipeline, training/evaluation code, backend module, tests, client screen, report |

## 5. Task list

### Phase 0: base and decisions (2026-11-11 to 11-13)

- [ ] Leader: collect Shuimu menu data. Food owner: catalog rows (names, prices, kcal with provenance), Discover and filters, then push.
- [ ] Leader: merge all members' branches into one base branch; `make test` passes on it.
- [ ] Approvals A1–A5 recorded in `DECISIONS.md`.
- [ ] Pick the first 10 dishes, preferably from Shuimu: common, visually distinct, with a catalog row.
- [ ] Name the data lead. Create `.local/vision-data/` folders.
- [ ] Agent: write `docs/vision/PHOTO_GUIDE.md` (done) and `ml/bite_vision/check_dataset.py`.

### Phase 1: collect and train v0 (11-12 to 11-17)

- [ ] Team: 30 or more photos per dish. Run `check_dataset.py` daily; it reports counts, duplicates and blurry/dark photos.
- [ ] Agent: embedding, head training, evaluation, export scripts and `make vision-train`.
- [ ] Agent: evaluation on a held-out split taken on **different days** (not random photos from the same meal), plus a confusion matrix.
- [ ] **Go/no-go for the pitch (11-17):** top-1 ≥ 80%, top-3 ≥ 95%, "unsure" on non-food photos ≥ 80%.
  If it fails, show a recorded clip at the pitch and continue toward the final.

### Phase 2: integrate the teaser (11-17 to 11-18, the feature freeze)

- [ ] Agent: `backend/app/modules/vision/`, `test_vision.py`, client confirm sheet behind a feature flag.
- [ ] Team: test on two real phones in canteen lighting. Rehearse a two-minute demo with a fallback dish.

### Phase 3: final build (11-25 to 12-14)

- [ ] Expand to about 25 dishes, 50 photos each. Retrain and re-evaluate.
- [ ] Meal-log, Passport stamp, streak and partner notification wiring (Together owner).
- [ ] Use pilot users' confirmed photos only with explicit opt-in; otherwise exclude them.
- [ ] Evaluation report and slide charts: accuracy per dish, confusion matrix, latency.

### Phase 4: freeze and rehearse (12-15 to 12-27)

- [ ] No retraining or dependency change after 12-15 except fixes. Tag the model version used in the demo.
- [ ] Two full rehearsals with presenter, operator and troubleshooter roles; an offline backup video.

## 6. Acceptance criteria (final)

1. On a held-out set taken on separate days: top-1 ≥ 85% and top-3 ≥ 97% over all dishes,
   with no dish below 70% top-1.
2. Median server latency ≤ 300 ms on the demo laptop; the whole flow from shutter to result
   takes ≤ 1.5 s on the demo LAN.
3. Non-food and unknown photos return `unsure` in ≥ 80% of the test set.
4. kcal and price shown always match the catalog row; the endpoint never invents nutrition.
5. Images are not written to disk. The size limit and authentication are enforced, and pytest covers them.
6. Works with no internet connection after setup.
7. `make test` passes. The GitHub Python share stays above 50%.

## 7. Risks

| Risk | Mitigation |
|---|---|
| Similar-looking dishes (different noodle soups) | Choose distinct dishes first. Use the venue hint to narrow candidates. Top-3 confirmation. |
| Too few photos, or all from one meal | The daily dataset check. Split by day. The team photographs every meal. |
| Canteen lighting differs from training | Photos in different lighting; brightness and color augmentation. Test in the actual demo room. |
| Overconfident wrong answers | Calibrated "unsure" threshold; the user always confirms. |
| Demo laptop slower than expected | Measure latency in Phase 2. MobileNetV3 is light. Pre-warm the model at startup. |
| Feature creep before the pitch | Hard freeze 11-18. The teaser is optional and gated. |

## 8. OPEN questions (owner decision)

- Exact first 10 dishes and their venues.
- Who owns `backend/app/modules/vision/` (proposed: shared, reviewed by Food and Together).
- Whether the confirm sheet lives in Planner, Together or a new camera entry point.
- Whether confirmed photos from pilot users may improve the model (opt-in design needed).
