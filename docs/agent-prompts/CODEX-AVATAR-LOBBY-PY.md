# Codex task — SHARED-AVATAR-LOBBY (Python/server half)

You are Codex, assistant to the lead agent (Claude Code) on NTHU BITE. The leader
approved this work on 2026-11-08 as a direct assignment (no Issue ID). Claude Code
is editing the client (`apps/client/src`, `apps/client/app`, e2e) **at the same time
in the same working tree** — never touch those paths.

## Read first
1. `AGENTS.md`, `DECISIONS.md` (top entries), `backend/app/modules/together/AGENTS.md`.
2. **`docs/features/SHARED-AVATAR-LOBBY.md` — the binding contract. Implement it exactly.**
   If something in it is impossible or ambiguous, choose the smallest compatible
   interpretation and record it under "Deviations" in your handoff (do not stop).
3. Existing code: `backend/app/modules/club/wardrobe.py`, `backend/app/modules/together/parties.py`,
   `backend/app/modules/together/community.py` (`members`), `scripts/check_character_asset.py`,
   `backend/tests/test_table_profile.py`, `backend/tests/test_parties.py`, `backend/tests/conftest.py`.

## Workspace rules
- The workspace has ~430 pre-existing uncommitted changes from the team. Do NOT
  commit, stash, reset, checkout, switch branches, reformat unrelated files or delete
  anything you did not create. No push, no PR, no network installs.
- Allowed paths only:
  - `scripts/avatar/**` (new), `scripts/check_character_asset.py`, `scripts/test_avatar_asset.py` (new)
  - `apps/client/assets/avatar/bite-avatar-v1.glb`, `apps/client/assets/avatar/bite-avatar-v1.json` (generated)
  - `backend/app/modules/club/wardrobe.py`, `backend/app/modules/club/avatar_catalog.py` (new)
  - `backend/app/modules/together/parties.py`
  - `backend/tests/test_avatar_v1.py`, `backend/tests/test_party_lobby.py` (new);
    `backend/tests/test_table_profile.py` / `test_table_profile_acceptance.py` only if a
    legacy assertion must change — keep legacy PUT `{palette,pose,revision}` working so this is rarely needed
  - `docs/API.md`, `docs/openapi.json` (regenerate with `scripts/export_openapi.py`)
  - `docs/handoffs/SHARED-AVATAR-LOBBY-PY.md` (new, from `templates/` handoff template)
- No new dependencies. Generator uses Python stdlib + Pillow (already in requirements).
- English for all code comments, messages and docs.

## Deliverables
1. **GLB generator** `scripts/avatar/generate_avatar.py` (split into modules under
   `scripts/avatar/` as you see fit: geometry primitives, body, garments, skeleton/
   animation, glTF writer). Deterministic output (byte-identical across runs).
   Stylized friendly campus character, smooth shading (computed normals), readable
   silhouette from far away (it is shown ~120px tall in a 5-person lobby). Garments
   are offset shells of the body surfaces so morphs and skinning keep them attached.
   Every skinned mesh carries all six morph targets with the same names and order.
   Embed the `Print_nthu` texture (generated with Pillow) inside the GLB. Keep GLB
   under 1.5 MB. Write the manifest JSON. CLI: `python scripts/avatar/generate_avatar.py
   --out apps/client/assets/avatar` refuses to overwrite unless `--force`.
2. **Asset check**: extend `scripts/check_character_asset.py` (keep its existing
   behavior for the old robot) to validate the new GLB: header/chunks, accessor bounds,
   required meshes/materials/morph names/clips/joints, triangle budget, manifest sha256.
   Tests in `scripts/test_avatar_asset.py` (determinism, validation passes, a corrupted
   copy fails).
3. **Catalog + validation** in `backend/app/modules/club/avatar_catalog.py`, wired into
   `wardrobe.py`: catalog response, Appearance v1 models (pydantic, `extra='forbid'`),
   rules (slot, color ids, `hides_bottom`, `requires`), `height` recomputation, legacy
   read/PUT conversion, public view (`height_cm: null`). Keep the BEGIN IMMEDIATE +
   revision 409 behavior. Keep `can_view_profile` for `/club/avatars/{id}`.
   Export a helper `public_appearance(db, user_id)` for the lobby.
4. **Table** in `parties.py`: `GET /together/parties/time-options` (declare the route
   before `/{identifier}`), `members_preview` on `PartyResponse` (joined viewers only),
   `GET /together/parties/{id}/lobby` (members only, 404 otherwise; reuse
   `require_party`; seats per contract; avatars visible to fellow members regardless
   of profile privacy, as approved).
5. **Tests**: `test_avatar_v1.py` (catalog shape, defaults, valid save, each 422 rule,
   409, legacy row read + legacy PUT, owner vs other `height_cm`, private profile 404
   on `/club/avatars`), `test_party_lobby.py` (non-member 404, member sees seats with
   host at 0 and join order, empty seats null, checked_in, private-profile member still
   visible in lobby, blocked pair cannot open, left member disappears, members_preview
   empty for outsiders, time-options 7 days and future-only slots).
6. **Docs**: API.md hunks + regenerated openapi.json; handoff with actual results.

## Checks to run and report (do not claim unrun checks)
```
backend/.venv/bin/python -m pytest backend/tests -q
backend/.venv/bin/python -m pytest scripts/test_avatar_asset.py -q
backend/.venv/bin/python -m ruff check backend/app backend/tests scripts/avatar scripts/check_character_asset.py
backend/.venv/bin/python scripts/avatar/generate_avatar.py --out <scratch dir> (twice, compare bytes)
backend/.venv/bin/python scripts/check_character_asset.py <new glb>
```

## Finish
End with a short summary: files changed, API deviations from the contract (if any),
test counts, anything Claude Code must adapt on the client. Do not commit.
