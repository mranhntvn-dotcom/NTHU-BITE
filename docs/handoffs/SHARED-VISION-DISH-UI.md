# SHARED-VISION-DISH-UI Handoff — Dish photo recognition

- **Assignment** — Direct user request on 2026-12-10
- **Agent** — Codex
- **Scope** — `apps/client/src/components/MealFinder.tsx`, the shared meal picker used by the journal
- **Status** — Ready for review

## Summary

Dish mode opens the camera or photo library and calls the existing `/vision/recognize` endpoint. A successful match shows the dish icon, stall, canteen and catalog price. Tapping the row fetches the catalog dish and opens the journal's confirmation step. An `unsure` result offers a new photo or canteen selection. The UI uses the server's status because candidate scores can be renormalized after catalog filtering.

Picker, scan and confirmation requests are locked against duplicate actions. Leaving the picker aborts its pending API request. Camera permission is requested on native platforms, and the web file picker opens directly from the press. Photo data is sent only to the configured BITE API. The existing Receipt flow shares the picker controls and keeps its separate endpoint.

## Checks

- TypeScript, ESLint on `MealFinder.tsx`, 156 client unit tests and Expo web export passed.
- Chromium at 390 px exercised file-picker cancellation, the real ONNX result for Li Ze croquette (`2098`), confirmation in the journal, the `unsure` state with a Manikaba photo and the Receipt endpoint's disabled state.
- Chromium at 320 px in Night Market exercised the missing-model message and canteen fallback. These browser tests used a disposable SQLite database and temporary catalog fixtures. Native camera and permission prompts need a physical-device check.

## Local integration

Set `BITE_VISION_MODEL_DIR` before starting FastAPI. For this prototype, from the repository root in PowerShell:

```powershell
$env:BITE_VISION_MODEL_DIR = (Resolve-Path '.local/vision-runs/four-dishes-20261210-142447/bundle').Path
```

The backend returns matches with IDs present in the active catalog. Li Ze croquette has a verified catalog ID. The other three prototype classes need catalog entries and model label mappings for the app to offer them. Use the existing manual picker when the model is unavailable or unsure.
