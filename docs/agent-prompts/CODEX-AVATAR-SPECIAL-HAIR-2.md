# CODEX-AVATAR-SPECIAL-HAIR-2 — Sleeker long hair for Lightning Knight

**Owner:** Codex (gpt-6.2-sol, high). Direct leader assignment 2026-11-19. Follow-up to your `CODEX-AVATAR-SPECIAL-HAIR` (handoff `docs/handoffs/CODEX-AVATAR-SPECIAL-HAIR.md`).
**Tree:** only the worktree you were started in. Do not commit, push or merge.

## Problem (leader feedback after an in-app test)
The Special outfits did not read as their characters. The lead reworked the costumes (`scripts/avatar/special.py`, now committed). Remaining hair issue: `Hair_flash_knight` reads as a bulky helmet: the crown and sides are too voluminous and the back mass stops around the shoulder blades.

## Target look (girl body; must still build on the boy)
- Sleek, straight, **waist-length** hair: flat close crown (little lift), long straight panels that fall behind the shoulders to about the girl's waist (`level(body, .38)` in `garments.py` terms), a few thin locks in front of each shoulder.
- Blunt straight fringe ending just above the eyebrows, with two long face-framing side locks to the chest.
- Keep the thin three-strand side braid and its small `HairTie` band, but bring it in front of the left shoulder so it is visible from the front.
- Silhouette from the front: the head should look about as wide as the face plus ear width, not wider.

## Constraints
- Edit only `Hair_flash_knight` in `scripts/avatar/special_hair.py`. Other styles stay byte-for-byte the same.
- Rebuild with `.venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar`; budgets ≤ 10 MB and ≤ 260k triangles per GLB; the style ≤ 8k triangles.
- `scripts/avatar/check_poses.py` must pass. No hair through the face, the breastplate or collar of `Dress_white_knight` (check with your rest-geometry intersection test against those meshes too).
- Render if your sandbox allows: `node scripts/avatar/render_preview.mjs out.png girl '{"meshes":["Hair_flash_knight","Face_sweet","Dress_white_knight","Legs_tights","Shoes_boots","Acc_rapier"],"colors":{"Hair":"#7A4A2E"}}' front,34,side,back 1 0.97 1600 700`; otherwise say so.

## Allowed files
`scripts/avatar/special_hair.py`, `apps/client/assets/avatar/*` (build output), `docs/handoffs/CODEX-AVATAR-SPECIAL-HAIR.md` (append a "Round 2" section).
