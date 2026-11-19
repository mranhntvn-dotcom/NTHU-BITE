# CODEX-AVATAR-HAIR-REDO — Rebuild the boy hairstyles and the four boy Special hairstyles

**Owner:** Codex (gpt-6.2-sol, high). The leader asked for this directly on 2026-11-19: "the boys' hair and the sample outfit characters are unwatchable, too ugly; redo the hair."
**Base:** `main` at `bf958c3`. **Tree:** use only your worktree. Do not commit, push or merge. Another Codex session is redoing clothes in parallel (`CODEX-AVATAR-OUTFIT-REDO`). Do not edit `garments.py`, `special.py`, `wardrobe.py` or any garment code.

## Target look (attached images)
- `Refs/New1.png` and `Refs/New2.png` are the team's style sheets: Play Together-style chibi, a big round head, soft rounded volumes.
- The boy hair there has these features:
  - **Silhouette:** about 1.10–1.15× the head width, with a rounded, cloud-like outline. Never a helmet with a hard rim.
  - **Fringe:** 5–7 thick, chunky clumps that fall to just above the eyebrows. They sweep slightly to one side. Each tip is soft and rounded-pointed. Small gaps between clumps show the forehead.
  - **Crown:** 1–2 small *ahoge* tufts.
  - **Sides:** short, ending about mid-ear. The ears stay visible. A small pointed sideburn tuft sits in front of each ear.
  - **Back:** tapers into 3–4 short pointed clumps at the nape, above the collar.
- Strands are **thick, rounded clumps** (8–15 mm deep) that overlap and give visible layering depth. They are not paper-thin knife blades and not one smooth shell.
- **Colour:** default dark brown/black. Each clump shows a soft lighter top and a darker underside. The current hair is one flat black blob. A single tint must still drive the colour (the `Hair` material is tinted by the client).

## What is wrong now (attached current renders)
- `boy-short.png`, `boy-part.png`: read as a hard bowl or helmet. The fringe is a jagged saw-tooth paper edge. The side view shows a flat sheet hanging behind the ear. There is no layering and no rounded clumps.
- `boy-messy.png`: thin black knife spikes stick out everywhere, like shredded paper. The back is a flat curtain.
- `p-sorcerer.png` (Blindfold Sorcerer): the white spikes read as a grey crown of leaves on a grey cap. The spikes are thin and leaf-shaped, and the hair under the blindfold looks like a bald grey shell.
- `p-curse.png` (Curse King): reads as a pink braided bun sitting on a dark grey swim cap (the `SpecialSash` "root" cap). The swept-back spikes are not visible.
- `p-vessel.png` (Rookie Sorcerer): reads as a pink cauliflower on a grey swim cap.
- `p-sword.png` (Black Swordsman): the closest one, but flat and sheet-like, with spiky paper edges.

## Deliverables (mesh names, catalog IDs and order unchanged)
Files are `scripts/avatar/hair.py` (`style_short`, `style_messy`, `style_part`) and `scripts/avatar/special_hair.py` (`style_sorcerer`, `style_curse_king`, `style_vessel`, `style_black_swordsman`). Both bodies build every style. Make each one look good on the boy and acceptable on the girl.

1. **Hair_short — "soft tousle":** the reference boy in New1 (left) and New2 "Boy Base". Volume on the crown, fringe as described above, short sides with the ears showing, tapered nape, one ahoge.
2. **Hair_part — "side part 7:3":** a clean side part. The fringe sweeps to the side in 3–4 broad rounded clumps that stay clear of the eyes. Sides are neat over the top of the ears. The back is rounded and tapered.
3. **Hair_messy — "layered shag":** like the black-haired boy in a suit in New2 (right) and New1 (bottom right).
   - The fringe has longer layered clumps that cover the eyebrows, with a centre-left part.
   - Side locks reach the cheekbone.
   - The nape has a few longer wisps.
   - Clumps are chunky and rounded.
4. **Hair_sorcerer — white, standing up:**
   - Tall upward volume like a soft white flame. About 18–24 thick rounded spikes point up and slightly back, fuller at the front.
   - The back and sides are short and close.
   - Hair spills over the top edge of the blindfold, and no bald shell is visible under it.
   - Default colour is white; it must not read grey (avoid dark self-shadowing geometry).
5. **Hair_curse_king — short spiky, swept up and back:**
   - Spikes are 5–9 cm long, light pink by default.
   - The undercut is a very thin fade below the temple line on the sides and back only. Make it the same hue, darker, so it reads as shading, never as a separate cap.
   - Remove the swim-cap look.
6. **Hair_vessel — short spiky:**
   - Short spiky pink-brown hair pointing up and slightly forward.
   - Two front bangs parted at the centre.
   - Subtle darker fade at the sides and nape, with no cap.
7. **Hair_black_swordsman — medium black, layered:**
   - A heavy fringe to the eyebrows in chunky rounded clumps.
   - Side locks to the jaw.
   - The back covers the nape with layered tips.

## Technical constraints
- Reuse and extend the shared `Kit` helpers in `scripts/avatar/hair.py`: `lock`, `strand`, `bang`, `cap`, `hairline`, `_fringe`, `_ring`. Add a better "clump" primitive if needed:
  - a thick lens or teardrop cross-section, a rounded tip, and slight twist;
  - give it a top-to-underside shading cue that still works with one tint, for example a vertex-colour or UV gradient into a small grayscale hair texture multiplied by the tint, if the writer/material path supports it.
  - Keep the toon shader look; the client uses `MeshToonMaterial` with the material colour as the tint, see `apps/client/src/avatar/AvatarFigure.tsx:69`.
- No hair may clip into the face, eyes or ears in front, ¾, side or back views, or in the Wave, Cheer or Sit poses.
- The `SpecialSash` "root" group for curse_king and vessel may be removed, or recoloured by sharing the `Hair` material. If you remove it, keep the client and catalog working. Update `apps/client/src/avatar/**` only where a removed material breaks it.
- **Budgets:**
  - Each GLB stays ≤ 10,000,000 bytes and ≤ 260,000 triangles (`build.py` enforces this).
  - Hair may add at most **+8,000 triangles per body** over the current boy 235,655 and girl 225,595, because the clothes session has its own +8,000.
  - Prefer fewer, better-shaped clumps over many thin ones.
- `check_poses.py` must pass.

## Allowed files
- `scripts/avatar/hair.py`
- `scripts/avatar/special_hair.py`
- `scripts/avatar/writer.py`, only if a texture or vertex-colour channel is needed
- `scripts/avatar/build.py`, only for the hair texture
- `apps/client/assets/avatar/*` (build output)
- `apps/client/src/avatar/**`, only if a material change requires it
- `docs/handoffs/CODEX-AVATAR-HAIR-REDO.md`

## Checks
- `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar`
- `.venv/bin/python scripts/avatar/check_poses.py`
- `cd apps/client && npm run typecheck && npm test`
- **Renders:** run `node scripts/avatar/render_preview.mjs <out.png> boy '{"meshes":["Hair_short","Face_bright","Top_tee","Bottom_wide","Shoes_sneakers"],"colors":{"Hair":"#2A2228"}}' front,34,side,back 2.2 1.0 1600 600` once for each of the 7 styles. For the Special styles, use their preset colours: sorcerer `#F4F4F6`, curse_king `#E8A3B0`, vessel `#E8A3B0`, black_swordsman `#1B1B22`. If Chromium cannot start in your sandbox, use the software rasteriser you used before and say so. Save the renders to `.cache/hair-redo/`.
- **Self-review:** compare every render with the reference sheets. Iterate until each style reads as rounded, chunky and layered at a glance.

## Handoff
`docs/handoffs/CODEX-AVATAR-HAIR-REDO.md`: what changed per style, triangle and byte counts, real check output, render paths, and what was not verified.
