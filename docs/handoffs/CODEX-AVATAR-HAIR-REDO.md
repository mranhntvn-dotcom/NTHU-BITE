# CODEX-AVATAR-HAIR-REDO Handoff — Seven hairstyles rebuilt

**Owner:** Shared avatar, direct assignment from the project leader  
**Agent:** Codex  
**Branch:** `agent/codex-hair-redo` · **Date:** 2026-11-19 · **Status:** Ready for review  
**Base:** `origin/main` at `bf958c3`. The worktree started at `03edd07`, which adds the two avatar briefs.  
**Scope and approval:** [Direct assignment](../agent-prompts/CODEX-AVATAR-HAIR-REDO.md)

The Round 2 section records the current exports. The preceding results describe the first review build.

## Summary

Both body variants use the rebuilt hair. The shared kit gives clumps an elliptical cross-section, a slight twist, and a rounded tip, with individual vertex clearance around the head and ears. The existing Hair texture now includes a grayscale ramp for the clump highlights and undersides. The same tint drives the entire style, including the fade on the pink crops.

| Style | Changes | Triangles per body |
| --- | --- | ---: |
| `Hair_short` | Six swept fringe clumps, two temple tips, one crown tuft, and a tapered nape. The hair is 1.144× the boy's scalp width and 1.136× the girl's, measured without ears. | 5,676 |
| `Hair_part` | One short sweep and three broad locks sweep across the 7:3 part above the eyes. | 4,416 |
| `Hair_messy` | Centre-left split, layers over the eyebrows, cheekbone-length locks, and longer nape tips. | 5,856 |
| `Hair_sorcerer` | 22 upward clumps with a slight backward sweep, pale shading, and shorter locks along the blindfold's top edge. | 7,296 |
| `Hair_curse_king` | Short pink clumps swept up and back, a clear forehead sigil, and a narrow shaded fade. | 9,216 |
| `Hair_vessel` | Forward-pitched pink crop with two centre-parted bangs and a shaded nape and temple fade. | 9,576 |
| `Hair_black_swordsman` | Heavy rounded fringe, long jaw locks, and layered tips over the nape. | 5,316 |

## Changed files

- `scripts/avatar/hair.py` adds the clump geometry and shade ramp and rebuilds the three regular styles.
- `scripts/avatar/special_hair.py` rebuilds the four Special styles and removes the two separate `SpecialSash` hair primitives. Clothing still uses that material as before.
- `apps/client/assets/avatar/bite-avatar-{boy,girl}.glb` and `bite-avatar-v3.json` are the rebuilt assets and manifest.

| GLB | Exact bytes | Triangles | Triangle change from `bf958c3` |
| --- | ---: | ---: | ---: |
| Boy | 9,522,908 | 231,351 | −4,304 |
| Girl | 9,138,636 | 221,291 | −4,304 |

## API, schema, and security impact

Mesh names, material names, order, catalog IDs, and the tint interface are preserved. The material removal is local to two hair meshes. The existing client resolves those meshes and applies the Hair tint as before. There is no API, database, migration, dependency, or privacy impact.

## Actual tests and results

- `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar` — passed. Both GLBs meet the 10,000,000-byte and 260,000-triangle caps and the hair triangle allowance. The [asset check](../../.cache/hair-redo/asset-verification.log) independently verified counts, hashes, the single Hair material on the rebuilt styles, and geometry outside those styles.
- `.venv/bin/python scripts/avatar/check_poses.py` — passed on both bodies. The [additional clearance check](../../.cache/hair-redo/clearance.log) sampled exported hair vertices and triangle centroids against the posed body at every clip keyframe and midpoint. No sample crossed the 2 mm threshold.
- `.venv/bin/python -m pytest -q scripts/avatar/test_textures.py` — 46 passed. The backend catalog-to-manifest test passed. The broader backend avatar API run stalled entering Starlette's `TestClient`. [Diagnostic](../../.cache/hair-redo/backend-api-diagnostic.log)
- `cd apps/client && npm run typecheck && npm test` — typecheck passed. The standard test run reported 24 passing files and one failure in `tests/api.test.mjs`. Isolating that file identified `listen EPERM` on the real localhost round trip. Running all other cases with `--test-isolation=none --test-skip-pattern='real localhost HTTP round trip'` passed 141 tests. Client lint exited successfully with 27 warnings and zero errors.
- `scripts/check_scope.py --owner social --base origin/main` with the exact authorized shared paths — reported only the two briefs already added by `03edd07`. The task diff against its starting HEAD was checked against the allowlist. `git diff --check` passed.

## Visual review

The seven calls to `render_preview.mjs` failed at the sandbox's blocked HTTP listener. A direct Chromium launch failed with `shutdown: Operation not permitted`. The fallback used Mesa llvmpipe to render the exported GLBs with the preview's soft toon ramp, the requested Hair tints, and the existing Special face and outfit meshes.

- [Boy turnarounds](../../.cache/hair-redo/boy-turnarounds.png) and [girl turnarounds](../../.cache/hair-redo/girl-turnarounds.png) include front, ¾, side, and back views. I compared all seven styles against New1, New2, and the supplied baseline renders.
- The individual 1600×600 boy views are `boy-{short,messy,part,sorcerer,curse_king,vessel,black_swordsman}.png` in `.cache/hair-redo/`.
- Wave, Cheer, and Sit renders for each style and body are saved as `{boy,girl}-<style>-poses.png` in the same directory. The [boy](../../.cache/hair-redo/boy-pose-review.png) and [girl](../../.cache/hair-redo/girl-pose-review.png) contact sheets show the ¾ and side views reviewed for pose clearance.

## Verification limits and integration

The renders cover the default body sliders and a sample of each pose. The numerical check samples the exported geometry and animation. Native device rendering, in-app Studio behavior, and the parallel outfit changes were outside this verification. Studio thumbnails were kept as supplied.

After bringing the hair and outfit source changes together, regenerate both GLBs and the manifest from the combined sources, then rerun the budgets and pose checks.

## PR description

Rebuild seven avatar hairstyles on both bodies with rounded overlapping clumps and tint-driven shading. Preserve catalog and mesh compatibility. Verified the regenerated assets, sampled pose clearance, TypeScript checks, and software turnarounds. The localhost test and browser preview are blocked by this sandbox. The backend API fixture timed out during startup.

## Round 2

Reviewed the lead's seven Chromium turnarounds in `.cache/review1/` against New1 and New2. The three regular cuts and Black Swordsman keep their fringe shapes and use a hairline that follows the tops of the ears. The Special crop bases now wrap behind the ears down to a natural nape. The pink fades and the white scalp below the blindfold use the same Hair material as their crowns.

- **Sorcerer** has ten upward and slightly backward spikes with tapered cross-sections. The peak rises 339 mm above the boy crown and 342 mm above the girl crown, approximately twice the first review height. Shorter locks overlap the top edge of `Acc_blindfold`, and the band is visible across the back.
- **Curse King** has eleven spikes that lift off the skull and sweep back over the crown. **Vessel** has ten shorter forward spikes and retains its two centre-parted bangs.
- The clump texture now runs from 56 to 255 in grayscale, up from 145 to 255. The same tint still drives the highlights, undersides, and fades.

| GLB | Exact bytes | Triangles | Triangle change from `bf958c3` |
| --- | ---: | ---: | ---: |
| Boy | 9,031,992 | 218,223 | −17,432 |
| Girl | 8,647,716 | 208,163 | −17,432 |

The [build](../../.cache/hair-redo-round2/build.log) and [asset audit](../../.cache/hair-redo-round2/asset-verification.log) passed. The audit checked the budgets, hashes, mesh names and order, and the single Hair material. The [pose check](../../.cache/hair-redo-round2/check-poses.log) and [sampled body clearance](../../.cache/hair-redo-round2/clearance.log) passed for both bodies. Clearance was sampled at every clip keyframe and midpoint with a 2 mm threshold. The [geometry check](../../.cache/hair-redo-round2/geometry.log) verified the new nape depth and crown height. TypeScript typecheck passed and all six [avatar client test files](../../.cache/hair-redo-round2/client-avatar-tests.log) passed. The full client and backend test suites were outside the second-round check.

- [Boy turnarounds](../../.cache/hair-redo-round2/boy-turnarounds.png) and [girl turnarounds](../../.cache/hair-redo-round2/girl-turnarounds.png) show front, ¾, side, and back views of all seven cuts. The Sorcerer renders include `Acc_blindfold`. [Boy detail](../../.cache/hair-redo-round2/boy-sorcerer.png) · [Girl detail](../../.cache/hair-redo-round2/girl-sorcerer.png)
- The [Chromium preview command](../../.cache/hair-redo-round2/chromium.log) stopped at the blocked local HTTP listener. The final previews use the Mesa llvmpipe fallback and the preview's soft toon ramp.
- The [Studio camera projection check](../../.cache/hair-redo-round2/studio-framing.log) fits the Sorcerer crest at the default height. At 200 cm the existing body and face cameras crop its tip on both bodies. This was measured from exported vertices and the app camera settings. Browser and native Studio framing still need a live check.
