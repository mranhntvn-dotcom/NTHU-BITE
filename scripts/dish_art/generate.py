"""Generate the BITE dish illustrations (Brutal sticker style) as SVG files.

Each category is drawn from simple shapes on a 240 x 240 canvas with thick ink outlines,
saturated food colors and no gradients, so the set stays consistent and small.

    python scripts/dish_art/generate.py            # writes design/dish-art/*.svg
    node scripts/dish_art/render.mjs               # renders them to apps/client/assets/dishes/*.png

Edit this file, not the generated SVG or PNG files.
"""
from __future__ import annotations

import argparse
import json
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "design" / "dish-art"
SIZE = 240

INK = "#1B1B1B"
PAPER = "#FFF4E0"
WHITE = "#FFFFFF"
RICE = "#FFFDF6"
AMBER = "#FFC531"
TOMATO = "#FF6B4A"
CORAL = "#FF8A6B"
MINT = "#8FE3C0"
PINK = "#FFB3C7"
GREEN = "#4FB86E"
BROWN = "#9C4A2A"
CUTLET = "#D9822B"
BREAD = "#F2B263"
CRUST = "#C9772E"
TEA = "#C98B55"
BROTH = "#E89A3C"
STROKE = 6


def attrs(fill: str = "none", stroke: str = INK, width: float = STROKE, **extra: str | float) -> str:
    """Return SVG presentation attributes; round joins keep the sticker look."""
    parts = [f'fill="{fill}"', f'stroke="{stroke}"', f'stroke-width="{width}"',
             'stroke-linejoin="round"', 'stroke-linecap="round"']
    parts += [f'{key.replace("_", "-")}="{value}"' for key, value in extra.items()]
    return " ".join(parts)


def path(d: str, fill: str = "none", **kw) -> str:
    return f'<path d="{d}" {attrs(fill, **kw)}/>'


def circle(cx: float, cy: float, r: float, fill: str = WHITE, **kw) -> str:
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" {attrs(fill, **kw)}/>'


def ellipse(cx: float, cy: float, rx: float, ry: float, fill: str = WHITE, **kw) -> str:
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {attrs(fill, **kw)}/>'


def rect(x: float, y: float, w: float, h: float, r: float = 0, fill: str = WHITE, **kw) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {attrs(fill, **kw)}/>'


def shadow(cx: float = 120, cy: float = 212, rx: float = 84) -> str:
    """Flat ink shadow the dish sits on."""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="10" fill="{INK}" opacity="0.18"/>'


def steam(xs: tuple[float, ...] = (92, 120, 148), top: float = 26, length: float = 36) -> str:
    out = []
    for i, x in enumerate(xs):
        y = top + (i % 2) * 8
        out.append(path(f"M{x} {y + length}c-9-9 9-14 0-{length / 2:.0f}c-6-6 3-10 0-{length / 2:.0f}",
                        width=5, opacity=0.9))
    return "".join(out)


def bowl(fill: str = TOMATO, rim: str = PAPER, y: float = 110) -> str:
    """A deep bowl whose rim ellipse sits at `y`."""
    body = path(f"M28 {y}h184c0 46-41 84-92 84s-92-38-92-84z", fill)
    band = path(f"M44 {y + 26}h152", width=4, opacity=0.35)
    return body + band + ellipse(120, y, 92, 20, rim)


def plate(y: float = 168, rx: float = 98) -> str:
    return ellipse(120, y + 6, rx, 26, INK, width=0) + ellipse(120, y, rx, 26, WHITE)


# --- categories -------------------------------------------------------------------------

def rice() -> str:
    dome = path("M46 110c6-40 42-62 74-62s68 22 74 62z", RICE)
    grains = "".join(ellipse(x, y, 5, 3, WHITE, width=2.5) for x, y in
                     ((78, 84), (100, 70), (124, 64), (150, 76), (168, 96), (92, 100), (138, 94)))
    cutlet = (path("M112 74l52-10 14 30-52 12z", CUTLET) +
              path("M128 72l6 30M146 68l6 30", width=4))
    greens = circle(70, 100, 11, GREEN) + circle(88, 108, 9, GREEN)
    return shadow() + bowl(TOMATO, RICE) + dome + grains + cutlet + greens


def noodle() -> str:
    broth = ellipse(120, 110, 80, 15, BROTH, width=0)
    noodles = path("M58 112c12-12 22 8 34-4s22 8 34-4 22 8 34-4 14 6 20 2", width=5, stroke=PAPER)
    beef = rect(70, 98, 30, 16, 6, BROWN, width=4)
    egg = ellipse(150, 104, 18, 11, WHITE, width=4) + ellipse(150, 104, 8, 5, AMBER, width=3)
    chopsticks = path("M150 30l50 92M168 22l40 98", width=7, stroke=INK) + \
        path("M150 30l50 92M168 22l40 98", width=3, stroke=AMBER)
    return (shadow() + steam((74, 102, 130)) + bowl(CORAL, PAPER) + broth + noodles + beef +
            egg + circle(118, 116, 4, GREEN, width=2) + circle(128, 110, 4, GREEN, width=2) + chopsticks)


def soup() -> str:
    broth = ellipse(120, 110, 80, 15, TOMATO, width=0)
    tofu = rect(76, 100, 18, 14, 3, WHITE, width=4) + rect(130, 104, 18, 14, 3, WHITE, width=4)
    spoon = path("M176 78l34-40", width=8) + ellipse(166, 94, 20, 12, WHITE, width=5,
                                                     transform="rotate(-48 166 94)")
    return (shadow() + steam() + bowl(MINT, PAPER) + broth + tofu +
            circle(110, 112, 5, GREEN, width=2.5) + spoon)


def dumpling() -> str:
    one = ("M{x} 150c0-38 24-58 44-58s44 20 44 58c-14 8-74 8-88 0z")
    pleats = "M{a} 104l-6 14M{b} 98v16M{c} 104l6 14"
    out = shadow(rx=96) + plate(166)
    for x in (34, 76, 118):
        out += path(one.format(x=x), RICE)
        out += path(pleats.format(a=x + 32, b=x + 44, c=x + 56), width=4)
    return out + circle(186, 160, 14, BROWN, width=4)


def bao() -> str:
    basket = rect(30, 128, 180, 70, 14, BREAD) + path("M30 152h180M30 176h180", width=4)
    bun = "M{x} 136c0-36 20-58 42-58s42 22 42 58z"
    swirl = "M{a} 92c8 6 16 6 22-2"
    out = shadow() + basket
    for x in (36, 120):
        out += path(bun.format(x=x), RICE) + path(swirl.format(a=x + 31), width=4)
    return out + circle(78, 118, 4, PINK, width=0) + circle(162, 118, 4, PINK, width=0)


def toast() -> str:
    slice_ = path("M54 196V96c-22-6-22-56 18-60 22-2 34 8 48 8s26-10 48-8c40 4 40 54 18 60v100z", CRUST)
    inner = path("M68 186V102c-16-6-14-44 12-46 18-2 28 8 40 8s22-10 40-8c26 2 28 40 12 46v84z", BREAD)
    spread = path("M74 120c14 10 30-6 46 4s34-4 46 6v20c-14-8-30 6-46-4s-32 6-46-4z", TOMATO, width=4)
    butter = rect(98, 148, 44, 30, 6, AMBER, width=4)
    return shadow() + slice_ + inner + spread + butter


def sandwich() -> str:
    bottom = path("M24 150h192c0 22-14 36-30 36H54c-16 0-30-14-30-36z", BREAD)
    lettuce = path("M24 150c10-14 20 8 30-6s20 8 30-6 20 8 30-6 20 8 30-6 20 8 30-6 20 8 30-2", GREEN, width=5)
    tomato = rect(44, 128, 50, 12, 6, TOMATO, width=4) + rect(110, 128, 50, 12, 6, TOMATO, width=4)
    cheese = path("M36 126h168l-20 12H56z", AMBER, width=4)
    top = path("M24 124c0-40 30-58 96-58s96 18 96 58z", BREAD)
    seeds = path("M80 86l6 3M120 78l6 3M160 88l6 3M100 100l6 3M142 100l6 3", width=4, stroke=RICE)
    return shadow() + bottom + lettuce + tomato + cheese + top + seeds


def burger() -> str:
    bottom = path("M44 170h152c0 18-12 28-28 28H72c-16 0-28-10-28-28z", BREAD)
    patty = rect(38, 140, 164, 30, 15, BROWN)
    cheese = path("M40 142h160l-18 22-20-12-22 18-20-18-22 16-20-14-20 10z", AMBER, width=4)
    lettuce = path("M36 136c10-12 18 6 28-6s18 6 28-6 18 6 28-6 18 6 28-6 18 6 28-6 18 6 24 0", GREEN, width=5)
    top = path("M40 130c0-52 36-76 80-76s80 24 80 76z", BREAD)
    seeds = path("M86 82l6 3M118 72l6 3M150 84l6 3M104 102l6 3M138 102l6 3", width=4, stroke=RICE)
    return shadow() + bottom + patty + cheese + lettuce + top + seeds


def wrap() -> str:
    body = path("M48 170L150 58c14-14 40 0 40 16L88 190c-14 14-42 0-40-20z", RICE)
    end = ellipse(170, 66, 26, 18, AMBER, transform="rotate(-48 170 66)")
    filling = (circle(162, 62, 7, GREEN, width=3) + circle(176, 70, 6, TOMATO, width=3) +
               circle(172, 56, 5, BROWN, width=3))
    grill = path("M84 150l38-42M102 168l38-42M70 132l34-38", width=4, stroke=CRUST)
    paper = path("M40 176l46-50 36 34-38 40c-14 12-48 0-44-24z", PINK)
    return shadow() + body + grill + end + filling + paper


def omelet() -> str:
    egg = path("M42 150c0-48 34-74 78-74s78 26 78 74z", AMBER)
    fold = path("M48 150h144", width=5)
    ham = path("M80 120l20-14M118 112l20-14M150 124l16-12", width=6, stroke=PINK)
    ketchup = path("M70 98c16-14 30 10 46-4s30 10 46-4", width=6, stroke=TOMATO)
    return shadow() + plate(162) + egg + fold + ham + ketchup


def pancake() -> str:
    out = shadow() + plate(176)
    for i, y in enumerate((150, 126, 102)):
        out += path(f"M44 {y}c0-14 34-22 76-22s76 8 76 22v14c0 14-34 22-76 22s-76-8-76-22z",
                    BREAD if i % 2 == 0 else CRUST)
    syrup = path("M60 96c20-16 100-16 120 0v12c-8 0-8 22-16 22s-8-18-16-18-10 30-20 30-8-28-18-28-10 16-20 16-8-14-14-14-14 12-16 2z",
                 BROWN, width=4)
    return out + syrup + rect(104, 70, 32, 20, 5, AMBER, width=4)


def snack() -> str:
    fries = "".join(rect(x, y, 14, 70, 4, AMBER, width=4) for x, y in
                    ((128, 46), (146, 40), (164, 50), (182, 46), (156, 30)))
    box = path("M118 96h96l-12 98h-72z", TOMATO)
    stripe = path("M126 120h80", width=5, stroke=WHITE)
    nuggets = "".join(path(f"M{x} {y}c-6-18 10-30 26-24 18 6 22 24 8 34-12 8-28 6-34-10z", CUTLET, width=5)
                      for x, y in ((34, 160), (70, 172), (52, 132)))
    return shadow() + fries + box + stripe + nuggets


def drinks() -> str:
    cup = path("M66 70h108l-14 128H80z", TEA)
    milk = path("M70 100h100", width=4, opacity=0.5)
    pearls = "".join(circle(x, y, 8, INK, width=0) for x, y in
                     ((92, 182), (110, 186), (128, 184), (146, 180), (100, 166), (120, 168), (138, 164)))
    lid = path("M58 70c0-24 26-38 62-38s62 14 62 38z", WHITE)
    band = rect(56, 64, 128, 14, 7, WHITE)
    straw = rect(124, 6, 16, 60, 6, PINK)
    label = rect(92, 110, 56, 34, 8, MINT, width=4)
    return shadow() + straw + cup + milk + pearls + lid + band + label


def combo() -> str:
    tray = rect(18, 120, 204, 82, 18, MINT)
    tray_lip = path("M30 138h180", width=4, opacity=0.4)
    mini = path("M32 128h100c0 30-22 50-50 50s-50-20-50-50z", TOMATO) + ellipse(82, 128, 50, 12, RICE)
    rice_top = path("M44 128c4-22 22-34 38-34s34 12 38 34z", RICE)
    cup = path("M150 84h50l-8 98h-34z", TEA) + rect(146, 76, 58, 12, 6, WHITE) + rect(176, 30, 10, 48, 4, PINK)
    return shadow(rx=100) + tray + tray_lip + mini + rice_top + cutlet_strip() + cup


def cutlet_strip() -> str:
    return path("M66 104l34-6 8 16-34 6z", CUTLET, width=4)


def dessert() -> str:
    pudding = path("M66 168l16-82h76l16 82z", AMBER)
    caramel = path("M80 96h80l-4 22c-10 10-22-8-36 2s-24-6-36 0z", BROWN, width=4)
    top = ellipse(120, 88, 40, 10, BROWN, width=5)
    cherry = circle(124, 66, 12, TOMATO) + path("M126 54c4-14 14-20 22-22", width=4)
    return shadow() + plate(172) + pudding + caramel + top + cherry


def plate_fallback() -> str:
    fork = path("M40 60v50M30 60v26c0 12 20 12 20 0V60M40 110v80", width=6)
    knife = path("M200 60c-14 10-14 40 0 52v78", width=6, fill=WHITE)
    dish = ellipse(120, 130, 66, 66, WHITE) + ellipse(120, 130, 44, 44, PAPER, width=4)
    garnish = circle(104, 120, 9, GREEN, width=4) + circle(132, 140, 11, TOMATO, width=4)
    return shadow(cy=208, rx=70) + fork + knife + dish + garnish


CATEGORIES: dict[str, tuple[Callable[[], str], str]] = {
    "rice": (rice, AMBER), "noodle": (noodle, AMBER), "soup": (soup, CORAL),
    "dumpling": (dumpling, MINT), "bao": (bao, PINK), "toast": (toast, MINT),
    "sandwich": (sandwich, PINK), "burger": (burger, MINT), "wrap": (wrap, AMBER),
    "omelet": (omelet, PINK), "pancake": (pancake, MINT), "snack": (snack, AMBER),
    "drinks": (drinks, PINK), "combo": (combo, AMBER), "dessert": (dessert, MINT),
    "plate": (plate_fallback, AMBER),
}


def svg(category: str) -> str:
    draw, _ = CATEGORIES[category]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" '
            f'width="{SIZE}" height="{SIZE}">{draw()}</svg>\n')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for name in CATEGORIES:
        (args.out / f"{name}.svg").write_text(svg(name), encoding="utf-8")
    manifest = {name: {"file": f"{name}.svg", "tile": tile} for name, (_, tile) in CATEGORIES.items()}
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(CATEGORIES)} illustrations to {args.out}")


if __name__ == "__main__":
    main()
