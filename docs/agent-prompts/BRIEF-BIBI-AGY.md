# BIBI-AGY briefs

Task: Bibi understands story-like requests through the local Antigravity CLI, and unverifiable
soft constraints no longer empty the answer. Decision: `DECISIONS.md`, "Bibi through the
Antigravity CLI and softer unverifiable constraints — 2026-11-13" (read it first; it is binding).
Owner: Food feature, leader direct assignment, no Issue. Branch `sprint/2026-11-12`.
Handoff: `docs/handoffs/BIBI-AGY.md` (create from `templates/HANDOFF_TEMPLATE.md`; each brief appends its section).

| Brief | Goal | Depends on |
|---|---|---|
| 01 | Backend: `agy` provider + soft-constraint search + tests + docs | none |
| 02 | Client: `"agy"` provider type, long wait, AI attribution | contract below (can run with 01) |

## Contract (both briefs)

`POST /food/bibi` request unchanged. Response `provider` is `"local" | "gemini" | "agy"`.
Other fields unchanged. With soft unsupported constraints the response may now contain dishes
**and** a warning naming what Bibi could not check. Requests with `agy` may take up to ~70 s.

---

## BRIEF 01 — backend

**Goal.** With `BIBI_ENABLED=true` and `BIBI_PROVIDER=agy`, `/food/bibi` sends the prompt to the
`agy` CLI, reads the structured `BibiIntent`, and searches the catalog. Soft constraints search
with a warning; allergens stay blocked.

**Acceptance.**
- These three prompts, with a monkeypatched agy returning the intents below, return dishes
  (given a menu that has matches) and the right warnings; prompt 2 returns **no dishes** (allergens):
  1. exam story → `{"diet":"vegetarian","max_price_twd":100,"tag":"soup","order":"random",...,"unsupported_constraints":[]}`
  2. gym story with "allergic to peanuts" and "nothing too spicy" → allergens + spice → empty, allergen warning
  3. Japan-friend story → `{"diet":"vegan","max_price_twd":199,"tag":"noodles",...,"unsupported_constraints":["location","unrecognized"]}` → dishes + "can't check location" style warning
- If agy fails (non-zero exit, timeout, bad JSON, `status` not `SUCCESS`, schema mismatch, binary missing): local parser result plus warning "AI is unavailable. Results use the local parser only." Never a 500.
- If the local parser saw an allergen word, the final intent keeps `allergens` even if agy dropped it.
- Gemini path behaves exactly as before (its gating tests still pass).
- Invalid numbers (`invalid_numeric_constraint`) still return no dishes, for every provider.
- A prompt whose final intent has **no** verifiable filter (diet `any`, no price, no protein, no tag, empty query) and any unsupported item returns no dishes with the existing "Try a diet, rice/noodles/soup, a TWD budget..." warning.

**Allowed files.**
- `backend/app/modules/food/bibi.py`
- `backend/tests/test_bibi.py`
- `backend/.env.example` (BIBI lines only)
- `docs/API.md` (the `POST /food/bibi` row, line ~137, and the Bibi settings paragraph, line ~231)
- `docs/handoffs/BIBI-AGY.md`, `docs/handoffs/INDEX.md` (one line)

**Reuse.**
- `BibiSettings` `bibi.py:25` (add fields here; keep `blank_is_unset` behavior for new strings).
- `gemini_intent` `bibi.py:190`: copy its `instructions` text into a module constant used by both providers; the agy function mirrors its error handling and raises `ProviderUnavailable`.
- `constrained_intent` `bibi.py:255`, `provider_limiter` (call `provider_limiter.check("agy")`), `local_intent`, `invalid_numeric_constraint`.
- Test helpers in `backend/tests/test_bibi.py:63` (`provider(...)`, `generated(...)`, `menu` fixture).

**Steps.**
1. Settings: `provider: Literal["gemini", "agy"] = "gemini"`, `agy_model: str = "gemini-3.8-flash-low"` (pattern `^[a-z0-9.-]{1,80}$`), `agy_bin: str = "agy"`. Env names `BIBI_PROVIDER`, `BIBI_AGY_MODEL`, `BIBI_AGY_BIN`.
2. `agy_intent(prompt, settings) -> BibiIntent`: `subprocess.run([settings.agy_bin, "-p", INSTRUCTIONS + "\n\nUser request:\n" + prompt, "--model", settings.agy_model, "--json-schema", <path to a temp file holding json.dumps(BibiIntent.model_json_schema())>, "--output-format", "json", "--sandbox", "--disable-slash-commands", "--print-timeout", "60s"], cwd=<fresh tempfile.TemporaryDirectory>, capture_output=True, text=True, timeout=70)`. No `shell=True`. Parse stdout JSON; require `status == "SUCCESS"`; validate `structured_output` with `BibiIntent.model_validate`. A `None` query becomes `""` before validation. Any failure → `ProviderUnavailable`.
3. In `search`: if `settings.enabled and settings.provider == "agy" and not invalid_numbers` → call agy (no `known_unsupported` / `negated` gates for agy), then `constrained_intent`, `provider = "agy"`. Keep the Gemini branch and its gates unchanged for `provider == "gemini"` (still needs key and model). Fallback warning text for agy: "AI is unavailable. Results use the local parser only."
4. After any provider: add every local `unsupported_constraints` item except `"unrecognized"` back into the final intent (dedupe, keep max 6).
5. Replace the "any unsupported → empty" block with:
   - `invalid_numbers` or `"allergens"` in the list → empty (allergens warning: "No suggestions: Bibi can't check allergens from this catalog. Ask the stall directly.");
   - other items and no verifiable filter → empty with the existing warning;
   - other items with a verifiable filter → continue the search and add "Bibi can't check <readable list> from this catalog, so those were not applied. Ask the stall." (readable: spice level, texture, calories or nutrition, location or opening hours, some other parts of your request).
6. `BibiResponse.provider` Literal adds `"agy"`.
7. Update tests: change only tests that encode the superseded "soft constraint → empty" rule, and say which ones in the handoff. Add tests for: the three stories (monkeypatch `subprocess.run` or the agy function), agy failure modes → local fallback, allergen kept when agy drops it, argv has no shell and contains `--sandbox`, settings parsing.
8. Docs: update the two `docs/API.md` places and `.env.example` (commented `BIBI_PROVIDER=agy`, `BIBI_AGY_MODEL=gemini-3.8-flash-low`).
9. Manual (optional, if `agy` is on PATH): one real call through the endpoint or `agy_intent` with story 3; record time and result in the handoff.

**Checks.**
- `cd backend && ../.venv/bin/python -m pytest tests/test_bibi.py -q`
- `cd backend && ../.venv/bin/python -m pytest -q` (full; report the count)
- `cd backend && ../.venv/bin/ruff check app/modules/food/bibi.py tests/test_bibi.py`

**Stop if.** A non-Bibi test fails because of your change; the agy JSON output shape differs from
`{"status": ..., "structured_output": {...}}` on a real call; a change outside Allowed files seems needed.

---

## BRIEF 02 — client

**Goal.** The Bibi box accepts `provider: "agy"`, waits long enough for it, tells the user it is
thinking, and credits the AI.

**Acceptance.**
- `BibiSearchResult.provider` is `'local' | 'gemini' | 'agy'`; `tsc` passes.
- The Bibi request uses a 75 000 ms timeout (others keep the 10 s default).
- While busy for more than ~4 s, the thinking bubble adds a line "Bibi is reading your story…" (English, accessible text).
- Result footer: `agy` → "Understood by AI (Gemini Flash via Antigravity) · ", `gemini` unchanged, `local` unchanged.
- Warnings already render; check a soft warning shows alongside dishes (no layout overflow at 390 px).

**Allowed files.**
- `apps/client/src/api/bibi.ts`
- `apps/client/src/components/BibiSearch.tsx`
- `docs/handoffs/BIBI-AGY.md`

**Reuse.**
- `request` signature `apps/client/src/api/client.ts:55-56`: `(path, init, protectedRequest = true, format = 'json', timeoutMs)`. Widen the local `Request` type in `bibi.ts` to accept these optional params and pass `true, 'json', 75000`.
- `Thinking` `BibiSearch.tsx:22`, `busy` state `:76`, footer text `:156`.

**Steps.**
1. Update the type and the timeout in `bibi.ts`.
2. In `BibiSearch.tsx`, add the delayed "reading your story" line inside the thinking bubble (clear timer on finish/unmount; respects reduced motion like `Thinking`).
3. Update the footer text for `agy`.

**Checks.**
- `cd apps/client && npx tsc --noEmit`
- `cd apps/client && npx eslint src/api/bibi.ts src/components/BibiSearch.tsx`
- `cd apps/client && npm test`

**Stop if.** Another caller of `createBibiApi` breaks; the change needs `client.ts` edits.
