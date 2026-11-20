"""Fill the LOCAL database with a small, believable demo community.

Works only through the running local API (default http://127.0.0.1:8000/api/v1),
so every server rule applies. Idempotent: a re-run reuses accounts and creates
nothing that already exists. Passwords are generated once into
.local/demo-accounts.json (git-ignored) and never printed.

Run `.venv/bin/python scripts/demo_photos.py` first for photos.
"""
import argparse
import base64
import datetime as dt
import hashlib
import io
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from create_test_account import NoRedirect, ProvisionError, local_api_url  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CREDENTIALS = ROOT / ".local" / "demo-accounts.json"
PHOTOS = ROOT / "backend" / "data" / "demo-photos"
TAIPEI = dt.timezone(dt.timedelta(hours=8))


def g(item, color):
    return {"item": item, "color": color}


# Two-letter body_type, then look. Base catalog only; no retired entries, no presets.
ACCOUNTS = [
    {"u": "demo.linh", "name": "Linh Nguyen", "bio": "Demo account · Curry rice on Mondays, bubble tea on Fridays.",
     "body_type": "female", "skin": "tone_2", "face": "sweet", "hair": ("long", "black"), "eyes": "brown",
     "top": g("shirt", "white"), "neck": g("tie", "wine"), "bottom": g("pleated_skirt", "grey"),
     "legwear": g("tights", "black"), "shoes": g("high_tops", "white")},
    {"u": "demo.minh", "name": "Minh Tran", "bio": "Demo account · Always hunting for the best beef noodle soup on campus.",
     "body_type": "male", "skin": "tone_3", "face": "bright", "hair": ("short", "black"), "eyes": "brown",
     "top": g("hoodie", "navy"), "bottom": g("cargo_pants", "khaki"), "shoes": g("sneakers", "white")},
    {"u": "demo.an", "name": "An Pham", "bio": "Demo account · Soy milk and a bao before the 8am lecture.",
     "body_type": "male", "skin": "tone_2", "face": "grin", "hair": ("messy", "chestnut"), "eyes": "hazel",
     "top": g("shirt", "sky"), "outer": g("blazer", "grey"), "bottom": g("straight_pants", "navy"),
     "shoes": g("loafers", "brown")},
    {"u": "demo.mei", "name": "Mei Chen", "bio": "Demo account · Rating every canteen dessert, one spoon at a time.",
     "body_type": "female", "skin": "tone_4", "face": "joy", "hair": ("twintails", "rose"), "eyes": "violet",
     "top": g("cardigan", "lilac"), "bottom": g("ruffle_skirt", "pink"), "shoes": g("boots", "brown")},
    {"u": "demo.kai", "name": "Kai Wang", "bio": "Demo account · Budget meals under 90 NT$, no regrets.",
     "body_type": "male", "skin": "tone_5", "face": "cool", "hair": ("part", "auburn"), "eyes": "black",
     "top": g("stripe_knit", "cream"), "outer": g("varsity", "purple"), "bottom": g("shorts", "denim"),
     "shoes": g("high_tops", "black")},
    {"u": "demo.yu", "name": "Yu-Ting Huang", "bio": "Demo account · Congee, tea eggs and late-night study snacks.",
     "body_type": "female", "skin": "tone_1", "face": "sparkle", "hair": ("bun", "silver"), "eyes": "blue",
     "dress": g("starry_dress", "night"), "shoes": g("sneakers", "purple")},
    {"u": "demo.hana", "name": "Hana Sato", "bio": "Demo account · Missing home, so I rate every katsu on campus.",
     "body_type": "female", "skin": "tone_6", "face": "shy", "hair": ("bob", "auburn"), "eyes": "green",
     "top": g("tee", "black"), "outer": g("varsity", "navy"), "bottom": g("wide_pants", "denim"),
     "shoes": g("loafers", "black")},
    {"u": "demo.tom", "name": "Tom Becker", "bio": "Demo account · Exchange student learning to love spicy noodles.",
     "body_type": "male", "skin": "tone_1", "face": "sleepy", "hair": ("messy", "blonde"), "eyes": "blue",
     "top": g("tee", "grey"), "outer": g("blazer", "black"), "bottom": g("wide_pants", "black"),
     "shoes": g("sneakers", "grey")},
]
NAMES = [a["u"] for a in ACCOUNTS]
CLOTHING_SLOTS = ("top", "neck", "outer", "bottom", "dress", "legwear", "shoes")

# (author index, purpose, caption, dish_id, photo?, poll options, verdict)
POSTS = [
    (1, "blog", "Braised beef noodle soup at Su Beef Noodles. The broth is rich and the noodles are chewy.", 67, True, None, "worth_it"),
    (0, "blog", "Original curry from Haofu is my comfort lunch. Cheap, hot and filling.", 1, True, None, "worth_it"),
    (2, "blog", "Soy milk and a custard bun for breakfast. Perfect before an early class.", 90, True, None, "okay"),
    (3, "blog", "Brown sugar bao as a dessert break. Soft and not too sweet.", 91, True, None, "worth_it"),
    (4, "blog", "Fried pork rib rice for 80 NT$. Big portion, solid budget pick.", 22, True, None, "worth_it"),
    (5, "blog", "Fish slice congee on a rainy evening at Fengyun. Warm and gentle.", 3138, True, None, "worth_it"),
    (6, "blog", "Curry pork donburi at Shuimu reminds me of home.", 2096, True, None, "okay"),
    (7, "blog", "Sichuan spicy beef noodle soup. I survived, and I want more!", 72, True, None, "worth_it"),
    (0, "question", "Which stall has the best chicken rice at Fengyun? I have only tried one so far.", None, False, None, None),
    (3, "question", "Is the Shuimu burger place open late on weekdays?", None, False, None, None),
    (4, "question", "Any tips for a filling dinner under 90 NT$?", None, False, None, None),
    (7, "question", "What is the mildest noodle soup on campus? My stomach is still learning.", None, False, None, None),
    (1, "poll", "Lunch tomorrow: what should I get?", None, False, ["Beef noodle soup", "Curry rice", "Bento"], None),
    (2, "poll", "Best breakfast on campus?", None, False, ["Soy milk and bao", "Egg pancake", "Burger"], None),
    (5, "poll", "Bubble tea or fresh tea after class?", None, False, ["Bubble tea", "Fresh tea"], None),
    (6, "poll", "Which canteen is your go-to?", None, False, ["Xiao Chi Bu", "Shuimu", "Fengyun"], None),
]
COMMENTS = ["Looks so good!", "Adding this to my list.", "I had this yesterday, agree!", "Which stall is this?",
            "Great pick for the price.", "Now I am hungry.", "Let's go together next time.", "Thanks for the tip!"]
CHATS = [
    (0, 1, ["Hey, are you free for lunch today?", "Yes! Fengyun at noon?", "Sounds good, I will save a seat.", "See you there."]),
    (2, 3, ["Did you try the brown sugar bao?", "Yes, it is amazing.", "I will get one tomorrow morning.", "Get there early, they sell out!", "Noted, thanks!"]),
    (4, 7, ["Tom, want to try the spicy beef noodles?", "Only if you stay close to the water.", "Deal. Thursday?", "Thursday works."]),
]
# (host index, member index, title, canteen_id, note)
TABLES = [(0, 5, "Lunch at Fengyun, join us!", 1003, "Relaxed lunch, newcomers welcome."),
          (4, 2, "Budget dinner at Xiao Chi Bu", 1001, "Sharing tips for meals under 90 NT$.")]
MEAL_DISHES = [1, 67, 22, 91, 90, 2016, 2096, 3046, 3179, 3190, 3011, 72]


def key(*parts):
    """Stable client_key (<=64 ASCII chars) so retries and re-runs never duplicate."""
    return "demo-" + hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:24]


def pick(seed, pool, low, high):
    """Deterministically choose low..high items from pool (stable across runs)."""
    ranked = sorted(pool, key=lambda x: hashlib.sha1(f"{seed}|{x}".encode()).hexdigest())
    count = low + int(hashlib.sha1(str(seed).encode()).hexdigest(), 16) % (high - low + 1)
    return ranked[:count]


def avatar_body(spec, revision):
    clothing = {slot: spec.get(slot) for slot in CLOTHING_SLOTS}
    return {"body_type": spec["body_type"], "skin": spec["skin"], "face": spec["face"],
            "hair": {"style": spec["hair"][0], "color": spec["hair"][1]}, "eyes": {"color": spec["eyes"]},
            "clothing": clothing, "accessories": [], "pose": "Idle", "revision": revision,
            "body": {"width": 50, "head": 50, "proportions": 50, "height_cm": 160 + 3 * NAMES.index(spec["u"])}}


def check_avatars(specs, wardrobe):
    """Raise if a look uses an unknown or retired catalog entry."""
    items = {i["id"]: i for i in wardrobe["items"]}
    faces = {f["id"]: f for f in wardrobe["faces"]}
    hair = {h["id"]: h for h in wardrobe["hair"]["styles"]}
    for s in specs:
        for entry in (faces[s["face"]], hair[s["hair"][0]]):
            if entry.get("retired"):
                raise ProvisionError(f"{s['u']} uses a retired catalog entry.")
        for slot in CLOTHING_SLOTS:
            if s.get(slot):
                item = items[s[slot]["item"]]
                if item.get("retired") or s[slot]["color"] not in {c["id"] for c in item["colors"]}:
                    raise ProvisionError(f"{s['u']} has an invalid {slot}.")


class Api:
    def __init__(self, base):
        self.base = local_api_url(base)
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def call(self, method, path, body=None, token=None, ok=(200, 201, 204)):
        headers = {"Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if token:
            headers["Authorization"] = "Bearer " + token
        data = json.dumps(body).encode() if body is not None else None
        for attempt in range(5):
            request = urllib.request.Request(self.base + path, method=method, headers=headers, data=data)
            try:
                try:
                    response = self.opener.open(request, timeout=60)
                except urllib.error.HTTPError as error:
                    response = error
                with response:
                    raw = response.read()
                    status = response.status
            except OSError:
                raise ProvisionError("Cannot reach FastAPI. Start the backend first; see docs/RUNNING.md.") from None
            if status == 429 and attempt < 4:
                time.sleep(3 * (attempt + 1))
                continue
            payload = json.loads(raw) if raw else None
            if ok and status not in ok:
                message = (payload or {}).get("error", {}).get("message", "") if isinstance(payload, dict) else ""
                raise ProvisionError(f"{method} {path} -> HTTP {status} {message}")
            return status, payload


def load_passwords():
    CREDENTIALS.parent.mkdir(parents=True, exist_ok=True)
    if CREDENTIALS.is_symlink():
        raise ProvisionError("Refusing a symlink for demo credentials.")
    data = json.loads(CREDENTIALS.read_text(encoding="utf-8")) if CREDENTIALS.exists() else {}
    if not isinstance(data, dict):
        raise ProvisionError("demo-accounts.json is invalid; preserved without overwriting.")
    missing = [n for n in NAMES if n not in data]
    if missing:
        data.update({n: secrets.token_urlsafe(24) for n in missing})
        descriptor = os.open(CREDENTIALS, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")
    return data


def photo_base64(path, square=False):
    from PIL import Image, ImageOps
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        if square:
            image = ImageOps.fit(image, (512, 512))
        image.thumbnail((1280, 1280))
        buffer = io.BytesIO()
        image.save(buffer, "JPEG", quality=85)
    return base64.b64encode(buffer.getvalue()).decode()


def taipei_today():
    return dt.datetime.now(TAIPEI).date()


class Seeder:
    def __init__(self, api):
        self.api, self.tokens, self.ids = api, {}, {}
        self.stats = dict.fromkeys(["accounts", "avatars", "profile_photos", "posts", "likes", "comments",
                                    "votes", "follows", "messages", "tables", "meals"], 0)
        self.stats["reused"] = 0

    def call(self, who, method, path, body=None, ok=(200, 201, 204)):
        return self.api.call(method, path, body, self.tokens[who], ok)

    def login_all(self):
        passwords = load_passwords()
        for spec in ACCOUNTS:
            u, cred = spec["u"], {"username": spec["u"], "password": passwords[spec["u"]]}
            status, session = self.api.call("POST", "/auth/login", cred, ok=(200, 401))
            if status == 200:
                self.stats["reused"] += 1
            else:
                status, session = self.api.call("POST", "/auth/register", cred, ok=(201, 200, 409))
                if status == 409:
                    raise ProvisionError(f"{u} already exists with another password; left untouched.")
                self.stats["accounts"] += 1
            self.tokens[u] = session["access_token"]
            self.ids[u] = session["user"]["id"]

    def profiles(self, photos):
        for i, spec in enumerate(ACCOUNTS):
            u = spec["u"]
            _, me = self.call(u, "GET", "/auth/me")
            if me.get("display_name") != spec["name"] or me.get("bio") != spec["bio"]:
                self.call(u, "PATCH", "/auth/me", {"display_name": spec["name"], "bio": spec["bio"]})
            if not me.get("avatar_path"):
                self.call(u, "POST", "/auth/me/avatar", {"image_base64": photo_base64(photos[i % len(photos)], True)})
                self.stats["profile_photos"] += 1
            _, avatar = self.call(u, "GET", "/club/avatar")
            if avatar["revision"] == 0:  # never customised: do not overwrite a look someone chose
                self.call(u, "PUT", "/club/avatar", avatar_body(spec, 0))
                self.stats["avatars"] += 1

    def connections(self):
        # Friend = mutual active follows, so everyone following everyone makes them all friends.
        count = lambda: sum(self.call(a, "GET", "/social/counts")[1]["following"] for a in NAMES)
        before = count()
        for a in NAMES:
            for b in NAMES:
                if a != b:
                    self.call(a, "POST", "/social/follows/" + self.ids[b])
        self.stats["follows"] = count() - before

    def own_posts(self, who):
        found, offset = {}, 0
        while True:
            _, page = self.call(who, "GET", f"/social/posts?limit=20&offset={offset}&scope=own")
            found.update({p["caption"]: p for p in page})
            if len(page) < 20:
                return found
            offset += 20

    def posts(self, photos):
        existing = {n: self.own_posts(n) for n in NAMES}
        self.post_map = []
        for n, (author, purpose, caption, dish_id, photo, options, verdict) in enumerate(POSTS):
            u = NAMES[author]
            post = existing[u].get(caption)
            if not post:
                body = {"purpose": purpose, "caption": caption, "visibility": "public"}
                if dish_id:
                    _, dish = self.call(u, "GET", f"/food/dishes/{dish_id}")
                    body.update(dish_id=dish_id, canteen_id=dish["canteen_id"])
                if photo:
                    _, ticket = self.call(u, "POST", "/capture/tickets", {"purpose": purpose})
                    body.update(image_base64=photo_base64(photos[(n * 3 + 1) % len(photos)]),
                                capture_ticket=ticket["id"], photo_source="camera")
                if verdict:
                    body["verdict"] = verdict
                if options:
                    body["poll_options"] = options
                _, post = self.call(u, "POST", "/social/posts", body)
                self.stats["posts"] += 1
            self.post_map.append((u, post))

    def interact(self):
        for n, (author, post) in enumerate(self.post_map):
            others = [x for x in NAMES if x != author]
            for u in pick(f"like{n}", others, 2, 6):
                _, seen = self.call(u, "GET", "/social/posts/" + post["id"])
                if not seen["liked"]:
                    self.call(u, "POST", f"/social/posts/{post['id']}/like")
                    self.stats["likes"] += 1
            _, have = self.call(author, "GET", f"/social/posts/{post['id']}/comments?limit=20&offset=0")
            done = {(c["owner_id"], c["text"]) for c in have}
            for j, u in enumerate(pick(f"comment{n}", others, 0, 3)):
                text = COMMENTS[(n + j * 3) % len(COMMENTS)]
                if (self.ids[u], text) not in done:
                    self.call(u, "POST", f"/social/posts/{post['id']}/comments", {"text": text})
                    self.stats["comments"] += 1
            if post["purpose"] == "poll":
                for j, u in enumerate(pick(f"vote{n}", others, 3, 6)):
                    _, seen = self.call(u, "GET", "/social/posts/" + post["id"])
                    if seen["poll"]["selected_id"] is None:
                        options = seen["poll"]["options"]
                        self.call(u, "POST", f"/social/posts/{post['id']}/vote",
                                  {"option_id": options[(n + j) % len(options)]["id"]})
                        self.stats["votes"] += 1

    def chats(self):
        for n, (a, b, lines) in enumerate(CHATS):
            ua, ub = NAMES[a], NAMES[b]
            _, convo = self.call(ua, "POST", "/together/conversations/direct", {"user_id": self.ids[ub]})
            for j, text in enumerate(lines):
                who = ua if j % 2 == 0 else ub
                _, before = self.call(who, "GET", f"/together/conversations/{convo['id']}/messages")
                if any(m.get("text") == text for m in before["items"]):
                    continue
                self.call(who, "POST", f"/together/conversations/{convo['id']}/messages",
                          {"client_key": key("chat", n, j), "kind": "text", "text": text})
                self.stats["messages"] += 1

    def tables(self):
        _, options = self.call(NAMES[0], "GET", "/together/parties/time-options")
        now = time.time()
        slots = []
        for day in options["days"][:2]:
            _, day_options = self.call(NAMES[0], "GET", "/together/parties/time-options?date=" + day["date"])
            for slot in day_options["slots"]:
                at = dt.datetime.fromisoformat(f"{day['date']}T{slot['time']}:00").replace(tzinfo=TAIPEI).timestamp()
                if at > now + 45 * 60:
                    slots.append(int(at))
        if len(slots) < 2:
            raise ProvisionError("No future table slots available.")
        # First slot today if there is one, then one at least two hours later.
        times = [slots[0], next((s for s in slots if s >= slots[0] + 7200), slots[-1])]
        for (host, member, title, canteen, note), at in zip(TABLES, times):
            h, m = NAMES[host], NAMES[member]
            _, mine = self.call(h, "GET", "/together/parties?scope=mine&state=upcoming&offset=0")
            party = next((p for p in mine["items"] if p["title"] == title and p["status"] == "open"), None)
            if not party:
                _, party = self.call(h, "POST", "/together/parties", {
                    "title": title, "note": note, "canteen_id": canteen, "scheduled_at": at, "capacity": 5,
                    "client_key": key("table", title, taipei_today()), "visibility": "public"})
                self.stats["tables"] += 1
            _, seen = self.call(m, "GET", "/together/parties/" + party["id"])
            if not seen["joined"]:
                self.call(m, "POST", f"/together/parties/{party['id']}/join")

    def meals(self):
        today = taipei_today()
        for i, u in enumerate(NAMES):
            _, logs = self.call(u, "GET", "/club/meals?limit=500")
            have = {m["client_key"] for m in logs["items"]}
            for j in range(4):
                k = key("meal", u, j)
                if k not in have:
                    self.call(u, "POST", "/club/meals", {
                        "client_key": k, "dish_id": MEAL_DISHES[(i * 3 + j * 5) % len(MEAL_DISHES)],
                        "meal_date": (today - dt.timedelta(days=j)).isoformat(), "actual_spend_twd": None})
                    self.stats["meals"] += 1

    def logout_all(self):
        for u, token in self.tokens.items():
            self.api.call("POST", "/auth/logout", token=token, ok=None)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8000/api/v1")
    args = parser.parse_args(argv)
    photos = sorted(PHOTOS.glob("*.jpg"))
    if not photos:
        print("BLOCKED: no photos. Run scripts/demo_photos.py first.")
        return 1
    try:
        api = Api(args.api)
        status, health = api.call("GET", "/health")
        if health.get("status") != "ok":
            raise ProvisionError("FastAPI health check failed.")
        seeder = Seeder(api)
        seeder.login_all()
        try:
            _, wardrobe = seeder.call(NAMES[0], "GET", "/club/wardrobe")
            check_avatars(ACCOUNTS, wardrobe)
            seeder.profiles(photos)
            seeder.connections()
            seeder.posts(photos)
            seeder.interact()
            seeder.chats()
            seeder.tables()
            seeder.meals()
        finally:
            seeder.logout_all()
    except (ProvisionError, OSError) as error:
        print("BLOCKED: " + str(error))
        return 1
    print("Demo seed summary (new this run):")
    for name, value in seeder.stats.items():
        print(f"  {name}: {value}")
    print("Passwords are saved in .local/demo-accounts.json (not printed).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
