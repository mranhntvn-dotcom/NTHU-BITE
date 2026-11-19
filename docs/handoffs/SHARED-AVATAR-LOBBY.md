# SHARED-AVATAR-LOBBY — personal avatar, NTHU wardrobe, 3D Table lobby (client + integration)

**Owner:** Coordinated Social (Profile/avatar) + Together (Table); lead Claude Code
**Agents:** Claude Code (client, review, integration); Codex `gpt-6.1-sol` high (Python half —
see [SHARED-AVATAR-LOBBY-PY](SHARED-AVATAR-LOBBY-PY.md))
**Branch:** existing `feature/accounts-together-reform`; direct leader assignment, no Issue ID
**Date:** 2026-11-08
**Status:** Automated verification passed; device/human review pending

Contract: [SHARED-AVATAR-LOBBY](../features/SHARED-AVATAR-LOBBY.md). Decision recorded in
`DECISIONS.md`. Leader chose: no commit snapshot first; NTHU name/purple allowed; members
see each other's avatars in the lobby; `/match` route. No commit, push, PR or merge made.

## Summary

- **Table** (`src/table/`): the 167-line `TableLobby` monolith is split into `TableCard`,
  `TableDetails`, `CreateTableSheet`, `FilterSheet`, `InboxSheet`, `LobbyStage`, `format`.
  Cards show seat avatars/open-seat rings, "Today 12:30 · in 2 h", one status label.
  Create uses server meal slots (lunch 11:00–13:30, dinner 17:00–20:00; refetched per day,
  local fallback) — free-text time removed. "Load more" replaces Previous/Next pages;
  notices auto-dismiss; filter count badge. Joined tables open a **3D lobby**: café table,
  members on an arc (host centre with gold ring), translucent open seats, checked-in
  members wave, 2D seat list below (also the accessible fallback). One primary action
  per state ("I'm here — confirm attendance" when the window is open).
- **Match**: `app/match.tsx` route; Table header has a heart icon entry.
- **Avatar** (`src/avatar/`): `AvatarFigure` (clone per person, mesh visibility, material
  colors, morph influences, Idle/Wave mixer, renders on demand, invalidates on change,
  skeleton reset between poses), `AvatarCanvas` + `fiber(.web).ts` adapters,
  `look.ts` (catalog ids → meshes/colors, session-cached catalog, print contrast),
  `PaperDoll` 2D fallback, `CharacterStage` (drag to rotate, failure boundary),
  `AvatarStudio` (Body · Skin & hair · Outfit · NTHU, steppers, swatches, pose,
  Save/Cancel/Undo, client mirrors hides/requires; Python re-validates).
  Removed robot-only `CharacterCanvas*`, `CharacterModel`, `Wardrobe` (untracked files).
- **Profile**: avatar is the hero with "Customize avatar"; tabs `Posts · Tables · Locker ·
  Only you`; CP/badges, My meals and Activity moved into owner-only `Only you`; Collection
  duplicate and repeated sample notices removed; preview hides `Only you` and private posts.
- **Server tweak by lead**: `time-options` narrowed from 26 half-hours (10:00–22:30) to
  13 usual meal slots. Codex's test still covers it.

## Files (client/integration half)

`apps/client/src/table/*` (new), `src/components/TableLobby.tsx`, `app/(tabs)/together.tsx`,
`app/match.tsx` (new), `app/_layout.tsx` (+match screen), `app/(tabs)/profile.tsx`,
`src/avatar/*`, `src/api/character.ts`, `src/api/parties.ts`,
`e2e/avatar-lobby.mjs` (new), `e2e/club.mjs`, `e2e/table-profile-acceptance.mjs`,
`backend/app/modules/together/parties.py` (slot window only), `DECISIONS.md`,
`docs/features/SHARED-AVATAR-LOBBY.md`, `docs/agent-prompts/CODEX-AVATAR-LOBBY-PY.md`.

## Actual checks (Linux, Python 3.13.15 venv in /tmp, Node 24.20.0)

| Check | Result |
| --- | --- |
| `pytest backend/tests -q` | 347 passed, 1 upstream warning |
| `pytest scripts/test_avatar_asset.py` | 9 passed |
| `ruff check backend/app backend/tests scripts/avatar` | clean |
| `tsc --noEmit`, `eslint app src` | clean |
| `npm test` | 63/63 passed |
| `node e2e/export-test.mjs` | web export OK, GLB bundled |
| `node e2e/avatar-lobby.mjs` | 7/7 gates |
| `node e2e/table-profile-acceptance.mjs` | 3/3 gates |
| `node e2e/club.mjs` | 8/8 gates |
| `node e2e/profile-banner.mjs` | 6/6 gates |

Screenshots: ignored `.cache/avatar-lobby/browser/` (profile-hero, studio, lobby,
lobby-sheet, profile-preview, asset-failure-fallback).

**Not run:** native iOS/Android (expo-gl) rendering, real devices/LAN, full-motion
(`BITE_BROWSER_MOTION=full`) runs, other e2e suites (social-v2, workflows, ui-review,
account-together-polish, auth-username), `scripts/check_scope.py` (mixed workspace).

## Known issues / follow-up

- `e2e/table-profile.mjs` tests the removed robot wardrobe and **will fail**; it is
  superseded by `e2e/avatar-lobby.mjs`. Deleting it was blocked by the agent permission
  guard — the leader should delete it (or ask the agent to with permission).
- `backend/.venv` in this clone is a Windows venv; Linux runs used `/tmp` runtimes.
- Old `RobotExpressive.glb`/`example-still.png` remain in `assets/avatar` (no longer
  bundled by any import); remove after `scripts/check_character_asset.py` legacy mode is retired.
- Avatar art is stylized/low-poly (7.3k triangles); a native-device performance check
  with a 5-person lobby is still needed.
- Exact NTHU garment visuals are generated approximations (purple + "NTHU" lettering).

## Security/privacy

Exact height only in owner responses; lobby/public views get `height_cm: null`. Lobby is
404 for non-members and respects blocks. No network/cloud asset, no face data.
