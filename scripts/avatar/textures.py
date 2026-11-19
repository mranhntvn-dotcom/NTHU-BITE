"""Deterministic, original avatar decals and tint multipliers using Pillow only.

UV convention: image left to right is u=0..1, top to bottom is v=0..1.
Composite tinted ``iris`` first, then ``face``. Both use binary alpha for
the runtime's alpha test. Generate a review sheet with ``--sheet DIRECTORY``.
"""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FACES = ("smile", "happy", "calm", "wink")
EYE_STYLES = ("round", "lash")

_SCALE = 4
_DARK = (40, 26, 26, 255)
_BLUSH = (249, 178, 176, 255)
_MOUTH = (150, 52, 58, 255)
_TONGUE = (240, 120, 124, 255)
_WHITE = (255, 255, 255, 255)


def _dimensions(size: tuple[int, int]) -> tuple[int, int]:
    if len(size) != 2 or any(type(value) is not int or value < 1 for value in size):
        raise ValueError("Texture dimensions must be positive integers")
    return size


def _square(size: int) -> int:
    _dimensions((size, size))
    return size


def _finish(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = image.resize(size, Image.Resampling.LANCZOS)
    image.putalpha(image.getchannel("A").point(lambda alpha: 255 if alpha > 110 else 0))
    return image


def _curve(start, control, end, steps=40):
    """Sample a quadratic curve for smooth original line art."""
    return [
        ((1 - t) ** 2 * start[0] + 2 * (1 - t) * t * control[0] + t * t * end[0],
         (1 - t) ** 2 * start[1] + 2 * (1 - t) * t * control[1] + t * t * end[1])
        for t in (index / steps for index in range(steps + 1))
    ]


def face_image(expression, style="round", layer="face", size=512) -> Image.Image:
    """Return separate face ink or greyscale open-eye ovals, in fixed decal UVs."""
    if expression not in FACES:
        raise ValueError(f"Unknown expression: {expression!r}")
    if style not in EYE_STYLES:
        raise ValueError(f"Unknown eye style: {style!r}")
    if layer not in ("face", "iris"):
        raise ValueError(f"Unknown face layer: {layer!r}")
    side = _square(size) * _SCALE
    image = Image.new("RGBA", (side, side))
    draw = ImageDraw.Draw(image)

    def ellipse(box, colour):
        draw.ellipse(tuple(value * side for value in box), fill=colour)

    def stroke(points, width, colour=_DARK):
        points = [(x * side, y * side) for x, y in points]
        thickness = max(1, round(width * side))
        draw.line(points, fill=colour, width=thickness, joint="curve")
        radius = thickness / 2
        for x, y in (points[0], points[-1]):
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=colour)

    open_eyes = (expression in ("smile", "wink"), expression == "smile")
    if layer == "iris":
        mask = Image.new("L", image.size)
        mask_draw = ImageDraw.Draw(mask)
        for cx, is_open in zip((0.285, 0.715), open_eyes):
            if is_open:
                mask_draw.ellipse(
                    tuple(value * side for value in (cx - 0.0675, 0.4075, cx + 0.0675, 0.5925)),
                    fill=255,
                )
        gradient = Image.new("L", (1, side))
        gradient.putdata([
            round(105 + 120 * max(0, min(1, (y / side - 0.4075) / 0.185)))
            for y in range(side)
        ])
        gradient = gradient.resize(image.size)
        image = Image.merge("RGBA", (gradient, gradient, gradient, mask))
        return _finish(image, (size, size))

    for index, (cx, is_open) in enumerate(zip((0.285, 0.715), open_eyes)):
        # Brows sit 0.07 above the top of the open oval.
        stroke(_curve((cx - 0.052, 0.349), (cx, 0.326), (cx + 0.052, 0.349)), 0.010)
        if is_open:
            ellipse((cx - 0.040, 0.433, cx - 0.006, 0.481), _WHITE)
            ellipse((cx + 0.014, 0.529, cx + 0.030, 0.553), _WHITE)
        elif expression == "calm":
            stroke(_curve((cx - 0.063, 0.505), (cx, 0.565), (cx + 0.063, 0.505)), 0.018)
        else:
            stroke(_curve((cx - 0.063, 0.510), (cx, 0.420), (cx + 0.063, 0.510)), 0.018)
        if style == "lash":
            direction = -1 if index == 0 else 1
            # Keep open-eye lashes beyond the oval, so only white ink overlaps iris.
            for offset, end_offset, y in ((0.071, 0.092, 0.468), (0.076, 0.101, 0.495)):
                stroke(((cx + direction * offset, y),
                        (cx + direction * end_offset, y - 0.023)), 0.012)
            if not is_open:
                stroke(((cx + direction * 0.055, 0.502),
                        (cx + direction * 0.083, 0.482)), 0.012)

    for cx in (0.20, 0.80):
        ellipse((cx - 0.075, 0.6125, cx + 0.075, 0.6975), _BLUSH)

    if expression in ("smile", "happy"):
        outline = (
            _curve((0.434, 0.680), (0.500, 0.697), (0.566, 0.680))
            + _curve((0.566, 0.680), (0.500, 0.825), (0.434, 0.680))
        )
        mouth_mask = Image.new("L", image.size)
        ImageDraw.Draw(mouth_mask).polygon([(x * side, y * side) for x, y in outline], fill=255)
        mouth = Image.new("RGBA", image.size, _MOUTH)
        ImageDraw.Draw(mouth).ellipse(
            tuple(value * side for value in (0.452, 0.723, 0.548, 0.780)), fill=_TONGUE,
        )
        image.paste(mouth, (0, 0), mouth_mask)
    elif expression == "calm":
        stroke(_curve((0.459, 0.703), (0.500, 0.742), (0.541, 0.703)), 0.010, _MOUTH)
    else:
        stroke(_curve((0.449, 0.702), (0.464, 0.752), (0.500, 0.716))
               + _curve((0.500, 0.716), (0.536, 0.752), (0.551, 0.702)), 0.010, _MOUTH)
    return _finish(image, (size, size))


def _smoothstep(value: float) -> float:
    value = max(0.0, min(1.0, value))
    return value * value * (3 - 2 * value)


def hair_texture(size=512) -> Image.Image:
    """Opaque grey multiplier with a feathered, fourteen-wave wrap-safe shine."""
    _square(size)
    phases = [0.006 * math.sin(2 * math.pi * 14 * x / max(1, size - 1)) for x in range(size)]
    pixels = []
    for y in range(size):
        v = y / max(1, size - 1)
        base = 204 + 15 * (1 - _smoothstep((v - 0.08) / 0.06))
        base -= 36 * _smoothstep((v - 0.36) / 0.40)
        for phase in phases:
            shine = math.exp(-0.5 * ((v - 0.24 - phase) / 0.011) ** 2)
            grey = round(base + (255 - base) * shine)
            pixels.append((grey, grey, grey, 255))
    image = Image.new("RGBA", (size, size))
    image.putdata(pixels)
    return image


def print_image(text="NTHU", size=(512, 256)) -> Image.Image:
    """White block letters with a transparent inline; no external font files."""
    width, height = _dimensions(size)
    mask = Image.new("L", (width * _SCALE, height * _SCALE))
    if not text.strip():
        return Image.new("RGBA", size)
    # Original block outlines for the campus wordmark, in a 5 x 7 grid.
    glyphs = {
        "N": [(0, 0), (1.4, 0), (3.6, 4.5), (3.6, 0), (5, 0), (5, 7),
              (3.6, 7), (1.4, 2.5), (1.4, 7), (0, 7)],
        "T": [(0, 0), (5, 0), (5, 1.4), (3.2, 1.4), (3.2, 7), (1.8, 7),
              (1.8, 1.4), (0, 1.4)],
        "H": [(0, 0), (1.4, 0), (1.4, 2.8), (3.6, 2.8), (3.6, 0), (5, 0),
              (5, 7), (3.6, 7), (3.6, 4.2), (1.4, 4.2), (1.4, 7), (0, 7)],
        "U": [(0, 0), (1.4, 0), (1.4, 5.6), (3.6, 5.6), (3.6, 0), (5, 0),
              (5, 6.2), (4.2, 7), (0.8, 7), (0, 6.2)],
    }
    if all(letter in glyphs for letter in text):
        raw = Image.new("L", (len(text) * 120 - 20 + 1, 141))
        draw = ImageDraw.Draw(raw)
        for index, letter in enumerate(text):
            draw.polygon([(index * 120 + x * 20, y * 20) for x, y in glyphs[letter]], fill=255)
    else:
        font = ImageFont.load_default(size=height * _SCALE)
        box = font.getbbox(text, stroke_width=max(1, height // 12))
        raw = Image.new("L", (box[2] - box[0], box[3] - box[1]))
        ImageDraw.Draw(raw).text((-box[0], -box[1]), text, font=font, fill=255,
                                 stroke_width=max(1, height // 12))
    raw = raw.crop(raw.getbbox())
    factor = min(width * _SCALE * 0.80 / raw.width, height * _SCALE * 0.76 / raw.height)
    raw = raw.resize((max(1, round(raw.width * factor)), max(1, round(raw.height * factor))),
                     Image.Resampling.LANCZOS)
    mask.paste(raw, ((mask.width - raw.width) // 2, (mask.height - raw.height) // 2))
    # Cut a fine channel between the solid core and the outer white stroke.
    inset = max(1, round(min(raw.size) * 0.018))
    inner = mask.filter(ImageFilter.MinFilter(inset * 2 + 1))
    core = inner.filter(ImageFilter.MinFilter(max(1, round(inset * 0.6)) * 2 + 1))
    mask = ImageChops.subtract(mask, ImageChops.subtract(inner, core))
    image = Image.new("RGBA", mask.size, _WHITE)
    image.putalpha(mask)
    return _finish(image, size)


def tie_texture(size=(64, 256)) -> Image.Image:
    """Opaque mid-grey/white 45-degree bands, five full pairs along v."""
    width, height = _dimensions(size)
    image = Image.new("RGBA", size)
    image.putdata([
        (grey, grey, grey, 255)
        for y in range(height) for x in range(width)
        for grey in (150 if ((x + y) * 10 // height) % 2 == 0 else 255,)
    ])
    return image


def _write_sheet(directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (1080, 880), "#F4EFF8")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=20)
    draw.text((24, 16), "NTHU BITE - avatar texture review", fill=_DARK, font=font)
    for row, style in enumerate(EYE_STYLES):
        for column, expression in enumerate(FACES):
            face = face_image(expression, style)
            iris = face_image(expression, style, "iris")
            face.save(directory / f"{expression}-{style}-face.png")
            iris.save(directory / f"{expression}-{style}-iris.png")
            # Preview the same multiplication that the runtime applies to iris RGB.
            tinted = ImageChops.multiply(iris, Image.new("RGBA", iris.size, "#3A2622"))
            preview = Image.new("RGBA", face.size, "#FFE2CF")
            preview = Image.alpha_composite(Image.alpha_composite(preview, tinted), face)
            preview = preview.resize((240, 240), Image.Resampling.LANCZOS)
            x, y = 24 + column * 264, 55 + row * 290
            sheet.paste(preview, (x, y))
            draw.text((x, y + 248), f"{expression} / {style}", fill=_DARK, font=font)
    hair, lettering, tie = hair_texture(), print_image(), tie_texture()
    for name, texture in (("hair", hair), ("print", lettering), ("tie", tie)):
        texture.save(directory / f"{name}.png")
    sheet.paste(hair.resize((240, 200), Image.Resampling.LANCZOS), (24, 645))
    draw.text((24, 850), "Hair multiplier", fill=_DARK, font=font)
    draw.rectangle((288, 680, 790, 825), fill="#6E5491")
    wordmark = lettering.resize((480, 240), Image.Resampling.LANCZOS)
    sheet.alpha_composite(wordmark, (300, 625))
    draw.text((300, 850), "White print / transparent inline", fill=_DARK, font=font)
    sheet.paste(tie.resize((48, 192)), (900, 645))
    draw.text((852, 850), "Tie multiplier", fill=_DARK, font=font)
    sheet.save(directory / "contact-sheet.png")
    print(f"Wrote textures and contact sheet to {directory}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet", required=True, type=Path, metavar="DIRECTORY")
    args = parser.parse_args()
    _write_sheet(args.sheet)


if __name__ == "__main__":
    main()
