"""The dish illustration generator and the client's category list must stay in sync."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from dish_art import generate

ROOT = Path(__file__).resolve().parents[1]


def client_categories() -> list[str]:
    source = (ROOT / "apps/client/src/dishCategory.ts").read_text(encoding="utf-8")
    block = re.search(r"DISH_CATEGORIES = \[(.*?)\] as const", source, re.S).group(1)
    return re.findall(r"'([a-z]+)'", block)


def test_generator_covers_exactly_the_client_categories():
    assert list(generate.CATEGORIES) == client_categories()


@pytest.mark.parametrize("category", list(generate.CATEGORIES))
def test_each_illustration_is_valid_svg_on_the_shared_canvas(category):
    root = ET.fromstring(generate.svg(category))
    assert root.tag.endswith("svg")
    assert root.get("viewBox") == f"0 0 {generate.SIZE} {generate.SIZE}"
    assert len(list(root)) >= 3, "an illustration needs more than a shadow"


def test_cli_writes_svgs_and_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.argv", ["generate.py", "--out", str(tmp_path)])
    generate.main()
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert set(manifest) == set(generate.CATEGORIES)
    for name, entry in manifest.items():
        assert (tmp_path / entry["file"]).read_text().startswith("<svg"), name
        assert re.fullmatch(r"#[0-9A-F]{6}", entry["tile"])


def test_bundled_pngs_exist_for_every_category():
    for name in generate.CATEGORIES:
        assert (ROOT / f"apps/client/assets/dishes/{name}.png").stat().st_size > 1000, name
