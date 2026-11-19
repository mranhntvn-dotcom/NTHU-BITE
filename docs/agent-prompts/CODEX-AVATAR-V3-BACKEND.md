# Codex task: avatar v3 backend (catalog, validation, migration, outfit codes)

You are Codex. Task id `SHARED-AVATAR-V3-BACKEND`, leader/owner-approved 2026-11-10 (direct assignment,
no Issue number). Claude Code built the new avatar assets and is rewriting the client renderer in
parallel; you own the Python half.

## Read first
`AGENTS.md`, `DECISIONS.md`, then **`docs/features/SHARED-AVATAR-V3.md` (the contract: follow it
exactly)**, `docs/features/SHARED-AVATAR-V2.md` for history, `docs/handoffs/SHARED-AVATAR-V3.md`.
Mesh/material names are in `apps/client/assets/avatar/bite-avatar-v3.json` once Claude exports it; until
then `.cache/avatar-v3/bite-avatar-v3.json` has the same names.

## Scope (edit only these)
- `backend/app/modules/club/avatar_catalog.py`, `wardrobe.py`, `outfits.py`, and the avatar parts of
  `backend/app/modules/together/parties.py` only if they import removed v2 names.
- Backend tests: replace/extend `backend/tests/test_avatar_v2.py`, `test_avatar_accessories.py`,
  `test_outfits.py`, `v2_support.py` as needed; add `backend/tests/test_avatar_v3.py`.
- `docs/API.md` (avatar/wardrobe/outfits sections), and create `docs/handoffs/SHARED-AVATAR-V3-BACKEND.md`
  from `templates/` (or the existing handoff style).
- Do **not** touch `apps/client/**`, `scripts/avatar/**` or the GLB assets. Do not add dependencies.

## Deliver
1. Catalog v3 exactly as the contract (`model_id: "bite_avatar_v3"`, `version: 3`): body types with
   `asset` and full `default`, faces (10, with `set`), eye colours, hair styles (7, with `set`) and
   colours, slots in the contract order, the 22 items with `meshes`, `tint`, `colors`, `requires`,
   empty accessories, poses. Keep the pydantic response model strict (`extra='forbid'`).
2. Appearance v3 model + validation rules from the contract (dress/top/bottom/neck/shoes rules,
   catalog ids and colours, height owner-only). Clear English error messages.
3. Migration on read: any stored v1/v2 appearance (and saved-outfit slot) becomes a valid v3 value per
   the contract (keep body_type, skin, hair colour, sliders, height). No DB schema migration.
4. Outfit codes: a new code version for v3 (catalog-index based, checksummed, no height), bump
   documented in `outfits.py`; v2-and-older codes are rejected with the existing generic error.
5. Tests: catalog shape and frozen ids, defaults validate, every rule rejects bad input, migration of
   representative v1 and v2 rows, outfit code round-trip for many random valid looks, public view hides
   height. Also a test that every mesh named in the catalog exists in the manifest's `mesh_names` and
   every `tint` key exists in `material_names` (read `apps/client/assets/avatar/bite-avatar-v3.json`,
   falling back to `.cache/avatar-v3/bite-avatar-v3.json`; skip with a clear reason if neither exists).
6. Run `cd backend && ../.venv/bin/python -m pytest` and report the real result. Do not hide failures;
   if an unrelated test fails, say so.

## Report
End with: files changed, test command + result, anything in the contract you found ambiguous (do not
silently change the contract; list proposed edits instead). Do not commit, push or merge.
