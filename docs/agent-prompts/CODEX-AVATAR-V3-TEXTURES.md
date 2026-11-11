# Codex task: avatar v3 textures (easy, self-contained)

You are Codex. Claude Code is rebuilding the avatar pipeline from the team's two new base meshes
(`Refs/boy_model_3d.glb`, `Refs/girl_model_3d.glb`): rig, skinning, garments, hair, GLB writer. You own
the **2D textures** only. Task id `SHARED-AVATAR-V3-TEXTURES`. Leader-approved 2026-11-10.

## Read first
`AGENTS.md`. Then look at `Refs/New1.png` and `Refs/New2.png` (the team's own concept boards): the
"Face Style Options" / "Face Options" panels show the face style to match. Original work only: do not
copy any other game's characters or assets, and never write another game's name in code or docs.

## Deliver: `scripts/avatar/textures.py` (Python 3 + Pillow only, deterministic)

```python
FACES = ('smile', 'happy', 'calm', 'wink')
EYE_STYLES = ('round', 'lash')

def face_image(expression, style='round', layer='face', size=512) -> PIL.Image  # RGBA, size x size
def hair_texture(size=512) -> PIL.Image       # RGBA, opaque
def print_image(text='NTHU', size=(512, 256)) -> PIL.Image   # RGBA, white on transparent
def tie_texture(size=(64, 256)) -> PIL.Image  # RGBA, opaque
```

### `face_image`
The decal is a square mapped onto the front of a big round chibi head. Decal space: u 0→1 = image left
→ right, v 0→1 = top → bottom. Fixed layout so Claude Code can place it:
- eye centres at (0.5 ± 0.215, 0.50); each eye about 0.135 wide × 0.185 tall (vertical oval);
- blush centres at (0.5 ± 0.30, 0.655), about 0.15 × 0.085, soft pink (#F9B2B0-ish), solid ellipse;
- mouth centred at (0.5, 0.715); thin eyebrows about 0.07 above the eyes; no nose (or a tiny dot).
- `layer='iris'`: only the open eye ovals, **greyscale** (darker at the top, about 105 → 225 at the
  bottom), everything else transparent. The app multiplies this by the eye colour.
- `layer='face'`: everything else: two white highlights per open eye (big upper-left, small
  lower-right, same side on both eyes), closed-eye strokes, brows, blush, mouth; `style='lash'` adds two
  or three short outer lashes per eye (also on closed eyes). The iris area itself stays transparent.
- Expressions: `smile` = both eyes open, small open smile with a tongue; `happy` = both eyes closed as
  upward arcs (^ ^), open smile; `calm` = both eyes closed as gentle downward arcs (sleepy), small closed
  smile; `wink` = figure's right eye open (image left), the other an upward arc, small "w" cat smile.
- Draw at 4x and downsample with LANCZOS, then **binarise alpha** (alpha > 110 → 255 else 0): the app
  renders these with alpha test, so there must be no semi-transparent pixels.
- Dark line colour about (40, 26, 26); mouth (150, 52, 58); tongue (240, 120, 124).

### `hair_texture`
A grey multiplier for tinted hair. v 0 = top of the head, v 1 = hair tips far below the head. Base
tone about 0.80 (204); slightly lighter (0.86) for v < 0.12; a soft, gently wavy **shine band** (tone
1.0, feathered edges, about 14 shallow waves across u, seamless when u wraps) centred at v ≈ 0.24 and
about 0.045 tall; tone falling smoothly to about 0.66 for v > 0.75. Must tile seamlessly in u.

### `print_image`
Bold collegiate block lettering of `text`, white (255,255,255,255) on transparent, centred, filling
about 80% of the width, with a 2-line look (solid letters with a thin transparent inline is fine).
Use only Pillow drawing (rectangles/polygons) or `ImageFont.load_default(size=...)`; binarise alpha.

### `tie_texture`
Diagonal stripes: mid grey (150) and white (255) alternating bands at 45°, about 5 pairs along the
height. It is multiplied by the tie colour.

## Also deliver
- `scripts/avatar/test_textures.py` (pytest): sizes/modes, determinism (two calls identical bytes),
  alpha is only 0 or 255 for face/print, iris layer is greyscale (R == G == B on opaque pixels), the iris
  and face layers of open eyes do not paint the same pixel except highlights over the iris, left/right
  symmetry of `smile` round within tolerance, hair texture tiles in u (first and last columns match
  within 2 levels).
- `.venv/bin/python scripts/avatar/textures.py --sheet .cache/avatar-v3-textures` writes a contact sheet
  PNG of all faces composited on a skin tone (#FFE2CF) with a brown eye tint (#3A2622), plus the other
  textures. Open the sheet and check it looks like the boards.
- Handoff `docs/handoffs/SHARED-AVATAR-V3-TEXTURES.md`: what was built, checks run with results.

## Rules
- Allowed paths only: `scripts/avatar/textures.py`, `scripts/avatar/test_textures.py`,
  `.cache/avatar-v3-textures/**`, your handoff. Claude Code is writing other files in `scripts/avatar/`
  at the same time: do not touch them.
- No commit, stash, reset, checkout, branch switch, push, downloads or new dependencies. English only.
  The workspace has many unrelated uncommitted changes: leave them alone.
- Run: `.venv/bin/python -m pytest scripts/avatar/test_textures.py -q` and report the real result.
