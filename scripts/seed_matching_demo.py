"""Explicit, additive local demo seed. Never called by application startup.

Use --apply to create fictional accounts/imported public posts. Dating discovery
requires explicit opt-in in the app, followed by each account choosing Like/Pass.
The automatic queue helper is retired; seeding never supplies dating consent.
"""

import argparse
import base64
import json
import os
import secrets
import sqlite3
import sys
import time
import uuid
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

PERSONAS = [
    (
        "demo_taster",
        "Demo Taster",
        22,
        "man",
        "IMG_7285.JPG",
        [0, 1],
        "Noodles, dumplings and a relaxed lunch.",
    ),
    (
        "demo_linh",
        "Demo Linh",
        21,
        "woman",
        "IMG_7309.JPG",
        [0, 1],
        "Soup weather is my favorite weather.",
    ),
    (
        "demo_aria",
        "Demo Aria",
        23,
        "woman",
        "IMG_7356.JPG",
        [4, 5],
        "Slow brunches, pancakes and cafe conversations.",
    ),
    (
        "demo_minh",
        "Demo Minh",
        24,
        "man",
        "IMG_7372.JPG",
        [2, 0],
        "Pizza debates and a comforting bowl of ramen.",
    ),
    (
        "demo_jules",
        "Demo Jules",
        26,
        "nonbinary",
        "IMG_7382.JPG",
        [3, 5],
        "Vegetable bowls and trying new plant-based lunches.",
    ),
    (
        "demo_kai",
        "Demo Kai",
        19,
        "man",
        "IMG_7409.JPG",
        [1, 2],
        "Dumpling enthusiast. Always curious about new sauces.",
    ),
    (
        "demo_mei",
        "Demo Mei",
        25,
        "woman",
        "IMG_7419.JPG",
        [3, 0],
        "A light lunch today, noodles tomorrow.",
    ),
    (
        "demo_alex",
        "Demo Alex",
        28,
        "nonbinary",
        "IMG_7398.JPG",
        [4, 2],
        "Breakfast for dinner and sharing the last pizza slice.",
    ),
    (
        "demo_ren",
        "Demo Ren",
        22,
        "man",
        "IMG_7294.JPG",
        [5, 1],
        "Avocado toast, dumplings and a good food story.",
    ),
]
SOURCE = "Synthetic local matching demo; not an actual NTHU menu or verified price"
STATE_FILE = ROOT / ".local/matching-demo.json"
NAMESPACE = uuid.UUID("784533b2-834f-4227-a835-7d3abe34019e")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_state(state):
    temporary = STATE_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, STATE_FILE)


def state_for_demo():
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not STATE_FILE.exists():
        state = {
            "kind": "local-matching-demo-v1",
            "accounts": {row[0]: {"password": secrets.token_urlsafe(16)} for row in PERSONAS},
        }
        with STATE_FILE.open("x", encoding="utf-8") as file:
            json.dump(state, file, indent=2)
    state = read_json(STATE_FILE)
    if state.get("kind") != "local-matching-demo-v1":
        raise ValueError("Unrecognized demo manifest; preserved without changes")
    if set(state["accounts"]) != {row[0] for row in PERSONAS}:
        raise ValueError("Unexpected demo accounts; inspect the private manifest")
    return state


def backup_database():
    from sqlalchemy.engine import make_url

    from app.core.config import settings
    from app.core.database import engine
    from app.main import verify_schema

    verify_schema(engine)
    path = Path(make_url(settings.database_url).database).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("This helper only seeds a SQLite file inside this local repository")
    target = (
        ROOT
        / ".local/backups"
        / (
            "bite-before-demo-"
            + datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            + "-"
            + uuid.uuid4().hex[:8]
            + ".db"
        )
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source:
        with closing(sqlite3.connect(target)) as destination:
            source.backup(destination)
    print("Private pre-seed backup:", target.relative_to(ROOT), flush=True)


def seed_catalog():
    from app.core.database import SessionLocal
    from app.modules.food.models import Canteen, Dish, Shop

    with SessionLocal() as db:
        for offset, name in enumerate(("Food stories hall", "Brunch corner")):
            identifier = 920001 + offset
            for model, values in (
                (
                    Canteen,
                    dict(
                        name="[DEMO] " + name,
                        area="Fictional local demo venue",
                        description="Local testing only; no real campus menu.",
                        source=SOURCE,
                        is_demo=True,
                    ),
                ),
                (
                    Shop,
                    dict(name="[DEMO] " + name, canteen_id=identifier, source=SOURCE, is_demo=True),
                ),
            ):
                existing = db.get(model, identifier)
                if existing and existing.source != SOURCE:
                    raise ValueError(
                        "Demo catalog ID is occupied; no existing catalog row was overwritten"
                    )
                if existing is None:
                    db.add(model(id=identifier, **values))
                    db.flush()
        dishes = [
            ("Ramen bowl", 110, "omnivore", ["noodles", "soup", "comfort"]),
            ("Momo dumplings", 85, "omnivore", ["comfort"]),
            ("Cheese pizza", 130, "vegetarian", ["comfort"]),
            ("Avocado salad", 90, "vegan", ["light"]),
            ("Fruit pancakes", 95, "vegetarian", ["comfort"]),
            ("Avocado toast", 80, "vegan", ["light"]),
        ]
        for index, (name, price, diet, tags) in enumerate(dishes):
            existing = db.get(Dish, 920001 + index)
            if existing and existing.source != SOURCE:
                raise ValueError("Demo dish ID is occupied; existing dish preserved")
            if existing is None:
                db.add(
                    Dish(
                        id=920001 + index,
                        name="[DEMO] " + name,
                        price_twd=price,
                        canteen_id=920001 if index < 3 else 920002,
                        diet=diet,
                        tags=tags,
                        description="Demo dish and price; not a verified campus offering.",
                        source=SOURCE,
                        is_demo=True,
                        available=True,
                    )
                )
        db.commit()


class DemoApi:
    def __init__(self, client):
        self.client, self.sessions = client, {}

    def call(self, username, method, path, body=None):
        headers = {"Authorization": "Bearer " + self.sessions[username]} if username else {}
        response = self.client.request(
            method,
            "/api/v1" + path,
            headers=headers,
            **({"json": body} if body is not None else {}),
        )
        if not response.is_success:
            raise RuntimeError(
                f"Demo operation {method} {path} failed (HTTP {response.status_code})"
            )
        return response.json() if response.content else None

    def sign_in(self, username, info, name):
        from sqlalchemy import select

        from app.core.database import SessionLocal
        from app.modules.auth.models import User

        with SessionLocal() as db:
            existing = db.scalar(select(User).where(User.username == username))
            if existing and info.get("id") and existing.id != info["id"]:
                raise ValueError("Demo user ID mismatch; existing account was not changed")
        body = {"username": username, "password": info["password"]}
        if existing:
            response = self.call(None, "POST", "/auth/login", body)
        else:
            response = self.call(None, "POST", "/auth/register", {**body, "display_name": name})
        self.sessions[username] = response["access_token"]
        info["id"] = response["user"]["id"]
        return response["user"]

    def close(self):
        for username in self.sessions:
            self.call(username, "POST", "/auth/logout")


def seed_accounts(api, state, photos, assets, sources):
    from app.core.database import SessionLocal
    from app.core.media import delete_image, save_image
    from app.modules.social.models import Post

    for username, name, age, gender, photo, favorites, story in PERSONAS:
        info = state["accounts"][username]
        profile = api.sign_in(username, info, name)
        save_state(state)
        if not info.get("prepared"):
            bio = (
                "Fictional local demo; sample portrait, not the pictured person's identity. "
                + story
            )
            api.call(username, "PATCH", "/auth/me", {"display_name": name, "bio": bio})
            encoded = base64.b64encode((photos / photo).read_bytes()).decode()
            if profile["avatar_path"] is None:
                api.call(username, "POST", "/auth/me/avatar", {"image_base64": encoded})
            if api.call(username, "GET", "/together/matching/profile") is None:
                canteens = sorted({920001 if index < 3 else 920002 for index in favorites})
                tags = sorted(
                    {
                        tag
                        for index in favorites
                        for tag in (
                            ["noodles", "soup", "comfort"]
                            if index == 0
                            else ["light"]
                            if index in (3, 5)
                            else ["comfort"]
                        )
                    }
                )
                api.call(
                    username,
                    "PUT",
                    "/together/matching/profile",
                    {
                        "age": age,
                        "gender": gender,
                        "preferred_gender": "any",
                        "min_age": 18,
                        "max_age": 100,
                        "bio": bio,
                        "photo_base64": encoded,
                        "preferences": {
                            "canteen_ids": canteens,
                            "shop_ids": canteens,
                            "dish_ids": [920001 + index for index in favorites],
                            "tags": tags,
                            "dietary": ["vegetarian"] if username == "demo_jules" else [],
                        },
                    },
                )
            info["prepared"] = True
            save_state(state)
        for index in favorites:
            source = sources[index]
            identifier = str(uuid.uuid5(NAMESPACE, username + ":" + source["key"]))
            with SessionLocal() as db:
                if db.get(Post, identifier):
                    continue
                encoded = base64.b64encode(
                    (assets / (source["key"] + ".jpg")).read_bytes()
                ).decode()
                key = save_image(encoded, aspect_ratio=4 / 5)
                caption = (
                    "[DEMO] " + source["title"] + ". " + story + "\n"
                    "Imported sample food photo, not a campus meal or camera check-in.\n"
                    f"Photo: {source['author']} / Unsplash. {source['source']}\n"
                    f"License: {source['license_url']}. Cropped and re-encoded."
                )
                db.add(
                    Post(
                        id=identifier,
                        owner_id=info["id"],
                        caption=caption,
                        media_key=key,
                        purpose="legacy",
                        visibility="public",
                        dish_id=920001 + index,
                        canteen_id=920001 if index < 3 else 920002,
                        created_at=int(time.time()) - index * 60,
                    )
                )
                try:
                    db.commit()
                except Exception:
                    db.rollback()
                    delete_image(key)
                    raise
        print(
            "Prepared",
            username,
            "with public imported food posts and saved matching preferences",
            flush=True,
        )


def write_instructions(state):
    lines = [
        "# Local matching demo",
        "",
        "Open http://localhost:8081.",
        "",
        "All accounts are fictional demo personas. Portraits are sample images, "
        "not their identities.",
        "No real user account, password or relationship was reset.",
        "",
        "Sign in as demo_taster, open Together, select the sharing consent "
        "and explicitly enable dating discovery. Both accounts choose Like to match.",
        "Edit your dating profile and discovery settings. Both accounts must explicitly opt in.",
        "Public imported food photos appear in Social > Community (and My posts for their owner).",
        "",
        "Use another browser/incognito window for the matched demo account "
        "to test replies and meal dates.",
        "Seeding never enables discovery or supplies Likes. Use both accounts manually.",
        "",
        "| Username | Password | Age | Gender |",
        "| --- | --- | --- | --- |",
    ]
    for username, _, age, gender, *_ in PERSONAS:
        lines.append(
            f"| {username} | {state['accounts'][username]['password']} | {age} | {gender} |"
        )
    (ROOT / ".local/DEMO_ACCOUNTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photos", type=Path)
    parser.add_argument("--assets", type=Path, default=ROOT / ".local/demo-assets")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--queue-only", action="store_true")
    parser.add_argument("--watch", action="store_true")
    args = parser.parse_args()
    if args.queue_only or args.watch:
        parser.error(
            "Automatic matching is retired. Enable dating discovery and Like manually in the app"
        )
    args.assets = args.assets.resolve()
    if args.photos:
        args.photos = args.photos.resolve()
    if not args.apply:
        parser.error("Explicit --apply is required; this creates local demo data")
    os.chdir(ROOT / "backend")
    sources = read_json(ROOT / "docs/data/demo-food-images.json")
    if not args.queue_only:
        if not args.photos:
            parser.error("--photos must point to the supplied portrait directory")
        for photo in [args.photos / row[4] for row in PERSONAS]:
            if not photo.is_file() or photo.stat().st_size > 5_000_000:
                raise ValueError("All selected portrait inputs must exist and be at most 5 MB")
        for source in sources:
            photo = args.assets / (source["key"] + ".jpg")
            if not photo.is_file() or photo.stat().st_size > 5_000_000:
                raise ValueError(
                    "Download the documented food assets (up to 5 MB each) before seeding"
                )
        backup_database()
        seed_catalog()
    elif not STATE_FILE.is_file():
        parser.error("Seed the demo before starting its queue helper")
    state = state_for_demo()
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as client:
        api = DemoApi(client)
        try:
            if args.queue_only:
                for username, name, *_ in PERSONAS:
                    api.sign_in(username, state["accounts"][username], name)
            else:
                seed_accounts(api, state, args.photos, args.assets, sources)
                write_instructions(state)
            print("Demo ready. Private login instructions: .local/DEMO_ACCOUNTS.md", flush=True)
        finally:
            api.close()


if __name__ == "__main__":
    main()
