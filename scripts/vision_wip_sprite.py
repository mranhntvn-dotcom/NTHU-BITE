"""Draw the original pixel-art dancer for the "dish recognition under construction" panel.

Writes apps/client/assets/vision/dance-01.png ... dance-10.png (160x160, transparent). Deterministic.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

FRAMES, GRID, SCALE = 10, 32, 5
OUT = Path(__file__).resolve().parent.parent / 'apps/client/assets/vision'
INK, SKIN, HAIR, COAT, SHADE, PANTS, SHOE = (
    (28, 24, 32), (244, 200, 160), (196, 98, 40), (214, 190, 140), (176, 150, 104), (60, 64, 96), (30, 30, 36))


def frame(i: int) -> Image.Image:
    img = Image.new('RGBA', (GRID, GRID), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    p = 2 * math.pi * i / FRAMES
    sway = round(2 * math.sin(p))            # side-step: whole body slides left and right
    bob = 1 if i % 2 else 0                  # little bounce on every beat
    x, top = 16 + sway, 5 + bob
    # legs: the front foot leads in the direction of travel, the other one follows
    lead = 1 if math.cos(p) >= 0 else -1
    d.rectangle([x - 3, 22 + bob, x - 1, 28], fill=PANTS); d.rectangle([x + 1, 22 + bob, x + 3, 28], fill=PANTS)
    d.rectangle([x - 3 + (2 * lead if lead < 0 else 0), 29, x - 1 + (2 * lead if lead < 0 else 0), 29], fill=SHOE)
    d.rectangle([x + 1 + (2 * lead if lead > 0 else 0), 29, x + 3 + (2 * lead if lead > 0 else 0), 29], fill=SHOE)
    d.rectangle([x - 4, 29, x - 1, 30], fill=SHOE) if lead < 0 else d.rectangle([x + 1, 29, x + 4, 30], fill=SHOE)
    # trench coat: long body, darker belt and collar
    d.rectangle([x - 4, top + 8, x + 4, top + 18], fill=COAT)
    d.rectangle([x - 4, top + 13, x + 4, top + 13], fill=SHADE)
    d.rectangle([x - 4, top + 8, x - 3, top + 9], fill=SHADE); d.rectangle([x + 3, top + 8, x + 4, top + 9], fill=SHADE)
    # arms swing up and down in opposite directions (classic arm swing)
    up = round(4 * math.sin(p * 2))
    d.rectangle([x - 7, top + 10 - up, x - 5, top + 15 - up], fill=COAT); d.rectangle([x - 7, top + 16 - up, x - 6, top + 16 - up], fill=SKIN)
    d.rectangle([x + 5, top + 10 + up, x + 7, top + 15 + up], fill=COAT); d.rectangle([x + 6, top + 16 + up, x + 7, top + 16 + up], fill=SKIN)
    # head with quiff
    d.rectangle([x - 3, top + 2, x + 3, top + 7], fill=SKIN)
    d.rectangle([x - 3, top, x + 4, top + 2], fill=HAIR); d.rectangle([x + 1, top - 2, x + 5, top], fill=HAIR)
    d.point([(x - 1, top + 4), (x + 2, top + 4)], fill=INK)
    d.line([(x, top + 6), (x + 1, top + 6)], fill=INK)
    return img.resize((GRID * SCALE, GRID * SCALE), Image.NEAREST)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for n in range(FRAMES):
        frame(n).save(OUT / f'dance-{n + 1:02d}.png')
