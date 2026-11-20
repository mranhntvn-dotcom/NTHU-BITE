"""Offline tests for the pure helpers of the demo seed."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_photos  # noqa: E402
import seed_demo  # noqa: E402


@pytest.mark.parametrize("name", ["CC0", "Public domain", "CC BY 4.0", "CC BY-SA 3.0", "CC BY-SA 4.0", "CC BY 2.0 de"])
def test_licence_accepted(name):
    assert demo_photos.licence_ok(name)


@pytest.mark.parametrize("name", ["CC BY-NC 4.0", "CC BY-ND 2.0", "CC BY-NC-SA 3.0", "Fair use", "", None, "GFDL"])
def test_licence_rejected(name):
    assert not demo_photos.licence_ok(name)


def test_keys_are_stable_short_and_distinct():
    assert seed_demo.key("a", 1) == seed_demo.key("a", 1)
    assert seed_demo.key("a", 1) != seed_demo.key("a", 2)
    assert 8 <= len(seed_demo.key("table", "x")) <= 64


def test_pick_is_deterministic_and_bounded():
    pool = [f"u{i}" for i in range(7)]
    for n in range(20):
        chosen = seed_demo.pick(f"like{n}", pool, 2, 6)
        assert chosen == seed_demo.pick(f"like{n}", pool, 2, 6)
        assert 2 <= len(chosen) <= 6 and len(set(chosen)) == len(chosen)


def test_avatar_variety():
    accounts = seed_demo.ACCOUNTS
    assert len(accounts) == 8 and len({a["u"] for a in accounts}) == 8
    looks = {(a["body_type"], a["skin"], a["face"], a["hair"], a["eyes"]) for a in accounts}
    assert len(looks) == 8
    assert {a["body_type"] for a in accounts} == {"male", "female"}
    assert all(a["bio"].startswith("Demo account ·") for a in accounts)
    for a in accounts:  # clothing rules: dress excludes top/bottom, otherwise both required
        assert a.get("dress") is None or not (a.get("top") or a.get("bottom"))
        assert a.get("dress") or (a.get("top") and a.get("bottom"))
        assert a["shoes"]


def test_posts_mix_and_polls():
    posts = seed_demo.POSTS
    assert len(posts) == 16 and {p[1] for p in posts} == {"blog", "question", "poll"}
    assert all(p[4] for p in posts if p[1] == "blog")
    assert all(2 <= len(p[5]) <= 4 for p in posts if p[1] == "poll")
