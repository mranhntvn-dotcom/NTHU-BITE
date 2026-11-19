"""Contract checks for local, tintable avatar textures (no renderer required)."""

import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageChops, ImageStat

from textures import EYE_STYLES, FACES, face_image, hair_texture, print_image, tie_texture


@pytest.mark.parametrize("expression", ("smile", "happy", "calm", "wink"))
@pytest.mark.parametrize("style", ("round", "lash"))
@pytest.mark.parametrize("layer", ("face", "iris"))
def test_face_contract_and_determinism(expression, style, layer):
    """Catch wrong dimensions, nondeterminism and alpha-test fringes."""
    first = face_image(expression, style, layer, size=128)
    assert first.mode == "RGBA"
    assert first.size == (128, 128)
    assert first.tobytes() == face_image(expression, style, layer, 128).tobytes()
    assert set(first.getchannel("A").get_flattened_data()) <= {0, 255}


def test_default_dimensions_and_catalog():
    assert FACES == ("smile", "happy", "calm", "wink")
    assert EYE_STYLES == ("round", "lash")
    assert face_image("smile").size == (512, 512)
    assert hair_texture().size == (512, 512)
    assert print_image().size == (512, 256)
    assert tie_texture().size == (64, 256)


@pytest.mark.parametrize("expression,open_centres", [
    ("smile", (0.285, 0.715)), ("wink", (0.285,)), ("happy", ()), ("calm", ()),
])
def test_iris_layout_gradient_and_closed_eyes(expression, open_centres):
    """Catch inverted v, wrong wink side, baked colour and stray iris paint."""
    iris = face_image(expression, layer="iris", size=512)
    opaque = [(x, y) for y in range(512) for x in range(512)
              if iris.getpixel((x, y))[3]]
    if not open_centres:
        assert not opaque
        return
    for x, y in opaque:
        r, g, b, _ = iris.getpixel((x, y))
        assert r == g == b
        assert any(abs((x + 0.5) / 512 - cx) <= 0.070 for cx in open_centres)
        assert 0.405 <= (y + 0.5) / 512 <= 0.595
    for cx in open_centres:
        x = int(cx * 512)
        assert 100 <= iris.getpixel((x, 210))[0] <= 115
        assert 215 <= iris.getpixel((x, 301))[0] <= 230
        bounds = iris.crop((x - 40, 200, x + 40, 310)).getbbox()
        assert bounds is not None
        assert 67 <= bounds[2] - bounds[0] <= 72
        assert 92 <= bounds[3] - bounds[1] <= 98


@pytest.mark.parametrize("style", ("round", "lash"))
@pytest.mark.parametrize("expression", ("smile", "happy", "calm", "wink"))
def test_face_iris_overlap_contains_only_white_highlights(expression, style):
    """Catch lashes/lines covering the tint layer or a baked eye fill."""
    face = face_image(expression, style, size=256)
    iris = face_image(expression, style, "iris", 256)
    overlap = 0
    for ink, eye in zip(face.get_flattened_data(), iris.get_flattened_data()):
        if ink[3] and eye[3]:
            assert ink[:3] == (255, 255, 255)
            overlap += 1
    assert (overlap > 0) == (expression in ("smile", "wink"))
    assert overlap < sum(pixel[3] > 0 for pixel in iris.get_flattened_data()) * 0.20 + 1


def test_open_eyes_have_two_highlights_on_same_side():
    face = face_image("smile", size=512)
    for cx in (0.285, 0.715):
        assert face.getpixel((int((cx - 0.023) * 512), 234)) == (255, 255, 255, 255)
        assert face.getpixel((int((cx + 0.022) * 512), 277)) == (255, 255, 255, 255)
        assert face.getpixel((int(cx * 512), 256))[3] == 0


def test_round_smile_is_symmetric_except_directional_highlights():
    alpha = face_image("smile").getchannel("A")
    # Lighting comes from the upper left of both eyes; exclude only those ovals.
    for left in (106, 326):
        alpha.paste(0, (left, 206, left + 80, 306))
    difference = ImageChops.difference(alpha, alpha.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    assert ImageStat.Stat(difference).mean[0] / 255 < 0.005


def test_expression_arcs_and_lashes_remain_visible_on_closed_eyes():
    happy = face_image("happy", size=512)
    calm = face_image("calm", size=512)
    # A happy arch peaks above the eye line; a sleepy arc dips below it.
    assert happy.getpixel((146, 238))[3] == 255
    assert happy.getpixel((146, 273))[3] == 0
    assert calm.getpixel((146, 273))[3] == 255
    assert calm.getpixel((146, 238))[3] == 0
    for expression in FACES:
        plain = face_image(expression, size=256)
        lash = face_image(expression, "lash", size=256)
        assert plain.tobytes() != lash.tobytes()
        for box in ((42, 108, 56, 136), (200, 108, 214, 136)):
            assert ImageChops.difference(plain, lash).crop(box).getbbox() is not None


def test_cheeks_and_mouth_colours():
    face = face_image("smile")
    assert face.getpixel((102, 335)) == (249, 178, 176, 255)
    assert face.getpixel((410, 335)) == (249, 178, 176, 255)
    colours = set(face.get_flattened_data())
    assert (150, 52, 58, 255) in colours
    assert (240, 120, 124, 255) in colours


@pytest.mark.parametrize("factory,size", [
    (hair_texture, 96), (print_image, (300, 140)), (tie_texture, (48, 192)),
])
def test_other_textures_modes_sizes_and_determinism(factory, size):
    kwargs = {"size": size}
    first = factory(**kwargs)
    assert first.mode == "RGBA"
    assert first.size == ((size, size) if isinstance(size, int) else size)
    assert first.tobytes() == factory(**kwargs).tobytes()


@pytest.mark.parametrize("size", (64, 257, 512))
def test_hair_wrap_and_multiplier_profile(size):
    hair = hair_texture(size)
    assert hair.getchannel("A").getextrema() == (255, 255)
    assert all(r == g == b for r, g, b, _ in hair.get_flattened_data())
    for y in range(size):
        assert abs(hair.getpixel((0, y))[0] - hair.getpixel((size - 1, y))[0]) <= 2
    assert 215 <= hair.getpixel((0, 0))[0] <= 223
    assert 200 <= hair.getpixel((0, int(size * 0.15)))[0] <= 210
    assert 164 <= hair.getpixel((0, size - 1))[0] <= 173
    assert max(hair.getpixel((0, y))[0] for y in range(size)) >= 245
    # The shine must undulate, rather than form a flat horizontal stripe.
    if size == 512:
        peaks = [max(range(105, 140), key=lambda y: hair.getpixel((x, y))[0])
                 for x in range(size)]
        assert max(peaks) - min(peaks) >= 4
        assert sum(peaks[x - 1] <= 123 < peaks[x]
                   for x in range(1, size - 1)) == 14


def test_print_is_centred_white_binary_alpha_and_accepts_custom_text():
    image = print_image()
    assert set(image.getchannel("A").get_flattened_data()) == {0, 255}
    assert all(pixel[:3] == (255, 255, 255) for pixel in image.get_flattened_data() if pixel[3])
    left, top, right, bottom = image.getbbox()
    assert 0.77 <= (right - left) / image.width <= 0.83
    assert abs((left + right) / 2 - image.width / 2) <= 1
    assert abs((top + bottom) / 2 - image.height / 2) <= 1
    assert print_image("BITE").tobytes() != image.tobytes()
    assert print_image("").getbbox() is None


def test_tie_stripes_are_opaque_grey_diagonal_and_five_pairs_tall():
    tie = tie_texture()
    assert tie.getchannel("A").getextrema() == (255, 255)
    assert all(r == g == b for r, g, b, _ in tie.get_flattened_data())
    column = [tie.getpixel((0, y))[0] > 200 for y in range(256)]
    assert 9 <= sum(a != b for a, b in zip(column, column[1:])) <= 10
    assert (150, 150, 150, 255) in set(tie.get_flattened_data())
    assert (255, 255, 255, 255) in set(tie.get_flattened_data())
    for y in range(0, 190, 13):
        assert tie.getpixel((5, y + 7)) == tie.getpixel((12, y))


@pytest.mark.parametrize("kwargs", [
    {"expression": "missing"}, {"expression": "smile", "style": "missing"},
    {"expression": "smile", "layer": "missing"}, {"expression": "smile", "size": 0},
])
def test_invalid_face_arguments_raise_value_error(kwargs):
    with pytest.raises(ValueError):
        face_image(**kwargs)


def test_sheet_cli_exports_all_layers_and_contact_sheet(tmp_path):
    """Catch a CLI that previews a subset or cannot run as the requested script."""
    result = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("textures.py")), "--sheet", str(tmp_path)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    for style in EYE_STYLES:
        for expression in FACES:
            for layer in ("face", "iris"):
                with Image.open(tmp_path / f"{expression}-{style}-{layer}.png") as texture:
                    assert texture.size == (512, 512)
    for filename in ("contact-sheet.png", "hair.png", "print.png", "tie.png"):
        with Image.open(tmp_path / filename) as texture:
            texture.verify()
