# SHARED-AVATAR-WARDROBE-V3-BACKEND Handoff — catalog expansion and outfit code v6

**Owner:** Shared avatar backend (Social / Together readers)  
**AI agent used:** Codex  
**Branch / PR / Issue:** Existing `feature/accounts-together-reform`; direct assignment, no Issue number or PR created  
**Date:** 2026-11-09  
**Status:** Ready for backend review; full suite passed with the documented sandbox-only polling workaround

**Owner scope / base commit:** `46b1f797614ab04d966f4d207de28013ec5ea970`. The workspace was already extensively dirty. Task changes were reviewed against pre-edit snapshots, without modifying Git state or unrelated work.

**Shared changes and approval:** The leader-approved [wardrobe v3 contract](../features/SHARED-AVATAR-WARDROBE-V3.md) and direct backend assignment authorize exactly the files below. Builds on [the shared-body handoff](SHARED-AVATAR-UNISEX.md). Claude Code owns the concurrent asset/script/client/design work; Codex did not edit those paths.

## Summary

- Appended the contract's 15 clothing items, seven hair styles and ten accessories, giving **31 clothing items, 16 hair styles and 34 accessories**. Existing entries, swatches and ordering are unchanged.
- New clothing uses eight swatches per item. Every varsity jacket swatch includes a contrasting sleeve `accent`. New accessories have three or four swatches each. Hair uses the existing five hair colours. Labels, meshes, slots, points and icons follow the binding contract; descriptions are English.
- New outfit saves write **v6**, with 121 payload bits in 16 bytes, CRC16 and 32 Crockford base32 digits: `BITE-` plus eight groups of four, **44 characters**.
- Decoding selects v6 for length 44, tries v5/v4/v3 for length 39 and v2 for length 29. Canonical re-encoding remains required. Unsupported legacy hair/accessory indices raise; v2 also rejects nonempty accessories instead of silently discarding them.

## Changed files

- `backend/app/modules/club/avatar_catalog.py` — append-only clothing, hair and accessory additions.
- `backend/app/modules/club/outfits.py` — v6 layout, six-bit accessory indices, length/pattern dispatch and legacy encoding guard.
- `backend/tests/test_avatar_v2.py` — counts and exact new clothing/hair catalog contract.
- `backend/tests/test_avatar_v1.py` — expanded catalog expectations while retaining legacy appearance tests.
- `backend/tests/test_avatar_accessories.py` — new accessory contract, every new accessory colour, frozen v4/v5 fixtures and updated v6 save expectations; existing v2/v3 fixtures retained.
- `backend/tests/test_outfits.py` — every new clothing/hair colour, length 44, single-digit tampering, checksum-valid malformed payloads and index 33 rejected in v2–v5.
- `docs/API.md` — wardrobe counts/swatches and outfit-code format/compatibility paragraphs.
- `docs/handoffs/SHARED-AVATAR-WARDROBE-V3-BACKEND.md` — this handoff and prepared PR description.

## API / schema / shared-contract impact

The existing wardrobe endpoint returns the appended entries; outfit saves now return 44-character v6 codes. Appearance/catalog schema version stays v2. Old saved codes retain their meaning and are not rewritten on read. No DB schema, migration, dependency, authentication or authorization change.

## Actual tests and results

- Test-first codec run before implementation: **30 failed**, with expected missing-catalog/39-versus-44-character failures. The additional legacy-v2 encoding guard was also verified with a failing test before its fix, then passed.
- Focused codec/compatibility tests: **49 passed, 47 deselected**, with one existing Starlette/AnyIO deprecation warning. This covered new colours, legacy fixtures and malformed codes without an API client.
- Requested full command, from `backend`: `../.venv/bin/python -m pytest -q` — **blocked by the sandbox**, bounded with a 45-second timeout (exit 124). It stalled during TestClient startup, before reporting tests.
- Diagnosis: the sandbox allows `socket.socketpair()` but rejects its wakeup `send()` with `PermissionError: [Errno 1] Operation not permitted`. A minimal AnyIO blocking portal hangs independently of the app. A diagnostic API test timed out at 35 seconds; its thread dump showed TestClient waiting on an idle selector.
- Full-suite fallback: `PYTHONPATH=/tmp/wardrobe-v3-test-support ../.venv/bin/python -m pytest -q` — **517 passed, 1 warning in 132.19 seconds** (exit 0). The temporary `/tmp/wardrobe-v3-test-support/sitecustomize.py` caps `selectors.EpollSelector.select` waits at 1 ms, allowing queued callbacks to run despite denied socket wakeups. It changes no repository code, test assertions or collection, and skips no tests. Final log: `/tmp/wardrobe-v3-full-final.log`.
- Ruff on both changed modules and all four changed test files: **zero new findings**. It exits 1 for **20 pre-existing E501 findings** (17 in `avatar_catalog.py`, two in `test_avatar_accessories.py`, one in `test_avatar_v2.py`). Every finding was compared against its original source line, not just the total count. Baseline/final JSON: `/tmp/wardrobe-v3-ruff-before.json`, `/tmp/wardrobe-v3-ruff-final.json`.
- Append-only check against pre-edit catalog snapshots: all original 16 clothing entries, nine hair styles and 24 accessories compare equal, including their swatches and order.
- `git diff --check -- docs/API.md` and task-specific added-line whitespace check: passed.
- `.venv/bin/python scripts/check_scope.py --owner social --base origin/main` — **failed on the pre-existing mixed workspace**, which contains 4,847 changed paths across owners/shared files. No policy, base, exemptions or unrelated files were changed to make it pass. Log: `/tmp/wardrobe-v3-scope.log`.

## Known problems / incomplete criteria

- The exact unmodified full-suite command needs a normal environment where local async wakeup socket sends are allowed. The fallback result must be read with the test-only polling limitation above.
- Client rendering, generated assets/icons, asset validation, TypeScript checks and manual browser/device UI were **not run by Codex**; they are Claude Code's concurrent scope. Asset/client integration and human visual acceptance remain follow-ups.
- Real users' stored outfit codes were not read or tested. Backward compatibility is verified with frozen fixtures and generated layouts.
- Existing Ruff findings and the repository-wide mixed-workspace scope failure remain.

## Integration notes

- Keep all existing catalog orders and swatch orders frozen. Clothing has reached its five-bit non-null limit (31); hair has reached its four-bit limit (16).
- Client/tooling must accept 44-character codes and include the contract's new meshes/icons. `sun_hat` is a hat; `halo`, `devil_horns` and `neko_headband` are not. Those client rules remain in Claude Code's scope.
- No commit, push, stash, reset, branch switch, merge or file deletion was performed. No saved database/media was upgraded.

## Security/privacy notes

Catalog-only cosmetic additions and bounded code decoding. Existing strict catalog/slot/colour/point validation, checksum, canonical encoding, ownership checks and height redaction remain. Codes carry no account identity, private height, pose or revision. No secrets, external services or cloud dependencies were introduced.

## Prepared PR description

**Title:** Expand avatar wardrobe and write backward-compatible outfit code v6

Append 15 clothing items, seven hair styles and ten accessories without changing existing catalog indices. New outfit saves return 44-character v6 codes with six-bit accessory indices; v2–v5 fixtures retain their meaning. Cover every new colour, malformed/tampered codes and legacy index overflow, and update the API contract.

**Validation:** See actual results above, including the sandbox polling limitation, zero new Ruff findings and mixed-workspace scope failure. No DB migration or dependency addition. Asset/client changes are coordinated separately with Claude Code. Human review is required before integration; no merge is requested here.
