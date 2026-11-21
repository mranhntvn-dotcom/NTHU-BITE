"""Demo bots: the eight demo.* accounts react to real users during a pitch demo.

A separate local process that acts only through the public local API (like
seed_demo.py), so every server rule, rate limit and notification applies.
Run `.venv/bin/python scripts/demo_bots.py`, stop with Ctrl+C. Needs
.local/demo-accounts.json from seed_demo.py. Bots never claim to be human.
"""
import argparse
import datetime as dt
import heapq
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from create_test_account import ProvisionError  # noqa: E402
from seed_demo import TAIPEI, ACCOUNTS, CREDENTIALS, NAMES, PHOTOS, Api, key, load_passwords, photo_base64  # noqa: E402

STATE = Path(os.environ.get("DEMO_BOTS_STATE") or CREDENTIALS.parent / "demo-bots-state.json")  # pitch.sh uses its own
STORY_COMMENTS = ["That looks delicious!", "Adding this to my list.", "Great pick, thanks for sharing!",
                  "Now I am hungry.", "Nice photo! Which stall is this?", "Love this one, great choice."]
GREETINGS = ["Hi {n}! This is a demo account, happy to talk food.", "Hey {n}, demo account here. What are you eating today?"]
CHATTER = ["Sounds good! Tell me more.", "Nice! I love talking about campus food.", "Haha, same here.",
           "Good thinking. Do you have a favourite canteen?"]
JOIN_LINES = ["Joining the table, see you there!", "Hi all, looking forward to lunch together!"]
SUGGEST = ["Try {d} at {c}, {p} NT$.", "{d} at {c} ({p} NT$) should fit.", "How about {d} at {c}? It is {p} NT$.", "I would go for {d} at {c}, {p} NT$."]
WELCOME = "Welcome to the table, {n}! Demo account host here. Glad you joined."
KEYWORDS = ["noodle", "rice", "curry", "tea", "bao", "soup", "burger", "dessert", "congee", "dumpling", "breakfast"]
TRIGGERS = ("eat", "recommend", "suggest", "lunch", "dinner", "hungry", "food", "try", "hear", "?")
REPLY_CAP, REPLY_WINDOW = 6, 3600
TABLE_CAP, TABLE_WINDOW = 4, 600
NEW_USER_DM = ["Hey! New on BITE? Ask me where to eat.", "Hi, welcome to BITE! Hungry? Ask me for a food tip."]
TABLE_TITLES = ["Quick lunch, anyone?", "Noodle break together", "Study break snacks", "Dinner before the library",
                "Dessert after class", "Budget meal buddies"]
TABLE_CANTEENS = [1001, 1002, 1003]
TABLE_CAP_OPEN, TABLE_CAP_RUN = 3, 8  # bot-hosted open tables at once / per persisted run
USERNAME_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789"
# (caption, dish_id, verdict): fresh text, never a seed caption, so ambient posts do not look like reposts
FRESH_POSTS = [
    ("Skipped the queue by going at 11:15. Best decision of my week.", 67, "worth_it"),
    ("Rainy day, hot bowl, happy me.", 3138, "worth_it"),
    ("Tried the combo today. Fine, not amazing.", 22, "okay"),
    ("Lab ran late so dinner was this. No complaints.", 1, "worth_it"),
    ("Sweet break between two lectures.", 91, "worth_it"),
    ("Breakfast of champions, or at least of sleepy students.", 90, "okay"),
    ("Spice level: brave. Stomach: regretting nothing.", 72, "worth_it"),
    ("Comfort food for a gloomy Tuesday.", 2096, "okay"),
    ("Found a calm corner and a big plate.", 2016, "worth_it"),
    ("Friend dragged me here and I am thankful.", 3011, "worth_it"),
    ("Two tables over, someone ordered the same. Good taste.", 67, "worth_it"),
    ("Portion size was a pleasant surprise.", 22, "worth_it"),
    ("Medium effort, medium reward, still tasty.", 1, "okay"),
    ("This one is going on my regular rotation.", 3138, "worth_it"),
    ("Dessert first, lecture later.", 91, "worth_it"),
]
HELLOS = ["Hi there, welcome!", "Hello, nice to see a new face at the table!", "Hey there, welcome!"]


def stamp():
    return dt.datetime.now().strftime("%H:%M:%S")


def log(bot, text):
    print(f"{stamp()} {bot}: {text}", flush=True)


def parse_request(text):
    """Return (max_price_twd or None, keyword or None, wants_food) from a chat message."""
    low = text.lower()
    m = re.search(r"(?:under|below|less than|within|<)\s*(?:nt\$?|twd|\$)?\s*(\d{2,4})|(\d{2,4})\s*(?:nt|twd|\$|dollars)", low)
    price = int(next(g for g in m.groups() if g)) if m else None
    keyword = next((k for k in KEYWORDS if k in low), None)
    return price, keyword, bool(price or keyword or any(t in low for t in TRIGGERS))


class Bots:
    def __init__(self, api, passwords, state_path=STATE, rng=None, clock=time.time, ambient=True, photos=()):
        self.api, self.passwords, self.state_path = api, passwords, state_path
        self.rng, self.clock, self.ambient, self.photos = rng or random.Random(), clock, ambient, list(photos)
        self.tokens, self.ids, self.by_name = {}, {}, {}
        self.queue, self.tick, self.ambient_posts, self.next_ambient = [], 0, 0, 0
        self.next_table, self.next_people = 0, 0
        self.dishes, self.bibi_cache = [], {}
        self.state = {"seen": [], "wm": {}, "handled": {}, "replies": {}, "baselined": False, "tables": {}, "tw": {}, "fresh": [], "ambient_tables": 0, "ambient_ids": []}
        if Path(state_path).exists():
            self.state.update(json.loads(Path(state_path).read_text(encoding="utf-8")))
        self.seen = set(self.state["seen"])

    # ---- plumbing
    def save(self):
        self.state["seen"] = sorted(self.seen)
        tmp = Path(str(self.state_path) + ".tmp")
        tmp.write_text(json.dumps(self.state), encoding="utf-8")
        tmp.replace(self.state_path)

    def first(self, event):
        """True once per event, persisted so a restart never reacts twice."""
        if event in self.seen:
            return False
        self.seen.add(event)
        return True

    def login(self, bot):
        _, s = self.api.call("POST", "/auth/login", {"username": bot, "password": self.passwords[bot]})
        self.tokens[bot], self.ids[bot] = s["access_token"], s["user"]["id"]
        self.by_name[s["user"]["display_name"]] = bot

    def req(self, bot, method, path, body=None):
        status, payload = self.api.call(method, path, body, self.tokens[bot], ok=None)
        if status == 401:
            self.login(bot)
            status, payload = self.api.call(method, path, body, self.tokens[bot], ok=None)
        if status >= 400:
            raise ProvisionError(f"{method} {path.split('?')[0]} -> HTTP {status}")
        return payload

    def real(self, user_id):
        return user_id not in self.ids.values()

    def plan(self, low, high, fn, *args):
        self.tick += 1
        heapq.heappush(self.queue, (self.clock() + self.rng.uniform(low, high), self.tick, fn, args))

    def run_due(self):
        while self.queue and self.queue[0][0] <= self.clock():
            _, _, fn, args = heapq.heappop(self.queue)
            try:
                fn(*args)
            except ProvisionError as error:
                log(args[0] if args else "bots", f"FAILED {fn.__name__}: {error}")
            except Exception as error:  # one bad action must never stop the bots mid-demo
                log(args[0] if args else "bots", f"ERROR {fn.__name__}: {type(error).__name__}: {error}")
        self.save()

    # ---- actions (each logs one line)
    def do_like(self, bot, pid):
        self.req(bot, "POST", f"/social/posts/{pid}/like")
        log(bot, f"liked post {pid[:8]}")

    def do_comment(self, bot, pid, purpose, caption=""):
        text = self.answer_text(bot, caption) if purpose == "question" else self.rng.choice(STORY_COMMENTS)
        self.req(bot, "POST", f"/social/posts/{pid}/comments", {"text": text})
        log(bot, f"commented on post {pid[:8]}: {text}")

    def do_vote(self, bot, pid):
        poll = self.req(bot, "GET", f"/social/posts/{pid}")["poll"]
        if not poll or poll["selected_id"] is not None:
            return
        option = self.rng.choice(poll["options"])
        self.req(bot, "POST", f"/social/posts/{pid}/vote", {"option_id": option["id"]})
        log(bot, f"voted on post {pid[:8]}")

    def do_follow_back(self, bot, uid, kind):
        if kind == "friend_request":
            try:
                self.req(bot, "POST", f"/social/friends/{uid}/accept")
                log(bot, f"accepted friend request from {uid[:8]}")
                return
            except ProvisionError:
                pass
        self.req(bot, "POST", f"/social/follows/{uid}")
        log(bot, f"followed back {uid[:8]}")

    def do_dm(self, bot, cid):
        convo = self.req(bot, "GET", f"/together/conversations/{cid}")
        if convo["kind"] != "direct":
            return
        if convo.get("request") and not convo["request"]["from_me"]:
            self.req(bot, "POST", f"/together/conversations/{cid}/request/accept")
        items = self.req(bot, "GET", f"/together/conversations/{cid}/messages")["items"]
        handled_key = f"{bot}|{cid}"
        done = self.state["handled"].get(handled_key, 0)
        incoming = [m for m in items if m["id"] > done and self.real(m["sender_id"]) and m["kind"] == "text"]
        if not incoming:
            return
        last = max(incoming, key=lambda m: m["id"])
        self.state["handled"][handled_key] = last["id"]  # one reply per incoming message batch
        recent = [t for t in self.state["replies"].get(handled_key, []) if t > self.clock() - REPLY_WINDOW]
        self.state["replies"][handled_key] = recent
        if len(recent) >= REPLY_CAP:
            log(bot, f"reply cap reached in {cid[:8]}")
            return
        text = self.reply_text(bot, last["text"], last["sender_name"], first=not recent)
        self.req(bot, "POST", f"/together/conversations/{cid}/messages",
                 {"client_key": key("bot-dm", bot, cid, last["id"]), "kind": "text", "text": text})
        recent.append(self.clock())
        log(bot, f"replied in chat {cid[:8]}: {text}")

    def do_join(self, bot, pid):
        party = self.req(bot, "GET", f"/together/parties/{pid}")
        if party["joined"] or not party["joinable"] or party["member_count"] >= party["capacity"]:
            return
        self.req(bot, "POST", f"/together/parties/{pid}/join")
        log(bot, f"joined table {pid[:8]}")
        self.watch(pid, [bot])
        self.plan(3, 8, self.do_table_say, bot, pid, self.rng.choice(JOIN_LINES))

    def do_table_say(self, bot, pid, text):
        cid = self.req(bot, "GET", f"/together/parties/{pid}")["conversation_id"]
        self.req(bot, "POST", f"/together/conversations/{cid}/messages",
                 {"client_key": key("bot-table", bot, pid, text), "kind": "text", "text": text})
        log(bot, f"said in table chat {pid[:8]}: {text}")

    def do_welcome(self, host, pid, text, other=None):
        self.do_table_say(host, pid, text)
        if other:
            self.plan(3, 8, self.do_table_say, other, pid, self.rng.choice(HELLOS))

    def do_table_reply(self, bot, cid, msg):
        text = self.reply_text(bot, msg["text"], msg["sender_name"], first=False)
        self.req(bot, "POST", f"/together/conversations/{cid}/messages",
                 {"client_key": key("bot-tchat", bot, cid, msg["id"]), "kind": "text", "text": text})
        log(bot, f"replied in table chat {cid[:8]}: {text}")

    def watch(self, pid, bots):
        """Remember which demo members sit at a table so real chat messages there get a reply."""
        t = self.state["tables"]
        t[pid] = {**t.get(pid, {}), "bots": sorted(set(t.get(pid, {}).get("bots", [])) | set(bots))}
        while len(t) > 6:
            t.pop(next(iter(t)))

    def do_ambient(self, _bot=None):
        left = [i for i in range(len(FRESH_POSTS)) if i not in self.state["fresh"]]
        if not left:
            return
        i = self.rng.choice(left)
        self.state["fresh"].append(i)
        caption, dish_id, verdict = FRESH_POSTS[i]
        bot = self.rng.choice(NAMES)
        dish = self.req(bot, "GET", f"/food/dishes/{dish_id}")
        ticket = self.req(bot, "POST", "/capture/tickets", {"purpose": "blog"})
        body = {"purpose": "blog", "caption": caption, "visibility": "public", "dish_id": dish_id,
                "canteen_id": dish["canteen_id"], "verdict": verdict, "capture_ticket": ticket["id"],
                "photo_source": "camera", "image_base64": photo_base64(self.rng.choice(self.photos))}
        post = self.req(bot, "POST", "/social/posts", body)
        self.ambient_posts += 1
        log(bot, f"ambient post {post['id'][:8]} ({self.ambient_posts}/10)")

    def do_greet(self, bot, uid):
        """Friendly message request to a brand-new real user."""
        convo = self.req(bot, "POST", "/together/conversations/direct", {"user_id": uid})
        text = self.rng.choice(NEW_USER_DM)
        self.req(bot, "POST", f"/together/conversations/{convo['id']}/messages",
                 {"client_key": key("bot-greet", bot, uid), "kind": "text", "text": text})
        log(bot, f"greeted new user {uid[:8]}: {text}")

    def do_follow(self, bot, uid):
        self.req(bot, "POST", f"/social/follows/{uid}")
        log(bot, f"followed new user {uid[:8]}")

    def do_ambient_table(self, _bot=None):
        """A bot opens a public table 30-90 min ahead (nearest valid slot if none), others join one by one."""
        explore = self.req(NAMES[0], "GET", "/together/parties?scope=explore&offset=0")["items"]
        mine = self.state["ambient_ids"]  # seeded tables do not count against the cap
        if sum(p["id"] in mine for p in explore) >= TABLE_CAP_OPEN:
            return
        host = self.rng.choice(NAMES)
        now = self.clock()
        slots = []
        options = self.req(host, "GET", "/together/parties/time-options")
        for day in options["days"][:2]:
            for s in self.req(host, "GET", "/together/parties/time-options?date=" + day["date"])["slots"]:
                at = int(dt.datetime.fromisoformat(f"{day['date']}T{s['time']}:00").replace(tzinfo=TAIPEI).timestamp())
                if at > now + 1800:
                    slots.append(at)
        if not slots:
            return
        near = [s for s in slots if s <= now + 5400]
        at = self.rng.choice(near) if near else min(slots)
        title = self.rng.choice(TABLE_TITLES)
        party = self.req(host, "POST", "/together/parties", {
            "title": title, "note": "Open to everyone, come say hi.", "canteen_id": self.rng.choice(TABLE_CANTEENS),
            "scheduled_at": at, "capacity": 5, "visibility": "public",
            "client_key": key("bot-table", host, int(now))})
        self.state["ambient_tables"] += 1
        self.state["ambient_ids"] = (mine + [party["id"]])[-10:]
        self.watch(party["id"], [host])
        log(host, f"opened table {party['id'][:8]} '{title}' ({self.state['ambient_tables']}/{TABLE_CAP_RUN})")
        delay = 0
        for bot in self.rng.sample([n for n in NAMES if n != host], self.rng.randint(2, 3)):
            delay += self.rng.uniform(8, 20)
            self.plan(delay, delay + 5, self.do_join, bot, party["id"])

    # ---- text helpers
    def bibi_pick(self, bot, prompt):
        """Top Bibi result for the text (cached per text, so one Bibi call); None on empty/error."""
        if prompt not in self.bibi_cache:
            try:
                dishes = self.bibi_search(bot, prompt)
            except (ProvisionError, OSError, ValueError, KeyError):
                dishes = []
            self.bibi_cache[prompt] = dishes[0] if dishes else None
        return self.bibi_cache[prompt]

    def bibi_search(self, bot, prompt):
        body = {"prompt": prompt[:1000], "limit": 5}
        if not hasattr(self.api, "opener"):  # fake API in tests
            return self.req(bot, "POST", "/food/bibi", body)["dishes"]
        request = urllib.request.Request(self.api.base + "/food/bibi", method="POST", data=json.dumps(body).encode(), headers={
            "Content-Type": "application/json", "Accept": "application/json", "Authorization": "Bearer " + self.tokens[bot]})
        try:
            with self.api.opener.open(request, timeout=8) as response:
                return json.loads(response.read())["dishes"]
        except urllib.error.HTTPError as error:  # Bibi is rate limited; fall back quietly
            raise ProvisionError(f"bibi HTTP {error.code}") from None

    def suggestion(self, d):
        return self.rng.choice(SUGGEST).format(d=d["name"], c=d["canteen"]["name"].split(" · ")[0], p=d["price_twd"])

    def find_dish(self, bot, text):
        """On-topic dish for the text: Bibi first, then keyword/price search; None if both are empty."""
        d = self.bibi_pick(bot, text)
        if d:
            return d
        price, keyword, _ = parse_request(text)
        if not (price or keyword):
            return None
        query = "/food/dishes?limit=20" + (f"&max_price_twd={price}" if price else "") + (f"&q={keyword}" if keyword else "")
        items = self.req(bot, "GET", query)["items"]
        return self.rng.choice(items) if items else None

    def answer_text(self, bot, caption):
        d = self.find_dish(bot, caption)
        return self.suggestion(d) if d else "Try asking at the canteen counter, the staff know the best picks!"

    def reply_text(self, bot, message, sender, first):
        wants_food = parse_request(message)[2]
        bot_greeting = self.rng.choice(GREETINGS).format(n=sender) + " " if first else ""
        if not wants_food:
            return bot_greeting + self.rng.choice(CHATTER)
        d = self.find_dish(bot, message)
        return bot_greeting + (self.suggestion(d) if d else self.rng.choice(CHATTER))

    # ---- polling
    def poll_feed(self):
        for post in self.req(NAMES[0], "GET", "/social/feed?tab=for_you&limit=30")["items"]:
            if not self.real(post["owner_id"]) or not self.first("post:" + post["id"]) or not self.state["baselined"]:
                continue
            pid, purpose = post["id"], post["purpose"]
            likers = self.rng.sample(NAMES, self.rng.randint(2, 4))
            for bot in likers:
                self.plan(4, 25, self.do_like, bot, pid)
            if purpose != "poll":
                for bot in likers[: self.rng.randint(1, 2)]:
                    self.plan(6, 25, self.do_comment, bot, pid, purpose, post["caption"])
            else:
                for bot in self.rng.sample(NAMES, self.rng.randint(2, 4)):
                    self.plan(4, 25, self.do_vote, bot, pid)
            log("bots", f"saw new post {pid[:8]} ({purpose}) from a real user")

    def poll_notifications(self):
        for bot in NAMES:
            wm = self.state["wm"].get(bot)
            path = "/notifications?limit=50" + (f"&after={wm}" if wm is not None else "")
            page = self.req(bot, "GET", path)
            if wm is None:
                self.state["wm"][bot] = page["watermark"]  # baseline: ignore older events
                continue
            for n in page["items"]:
                self.state["wm"][bot] = max(self.state["wm"][bot], n["id"])
                if n["kind"] in ("follow", "friend_request") and self.real(n["target_id"]):
                    if self.first(f"follow:{bot}:{n['target_id']}:{n['kind']}"):
                        self.plan(4, 25, self.do_follow_back, bot, n["target_id"], n["kind"])
                elif n["kind"] in ("message", "message_request") and self.first(f"note:{bot}:{n['id']}"):
                    self.plan(3, 10, self.do_dm, bot, n["target_id"])

    def poll_tables(self):
        for p in self.req(NAMES[0], "GET", "/together/parties?scope=explore&offset=0")["items"]:
            host = self.by_name.get(p["host_name"])
            if host is None:
                if self.first("table:" + p["id"]) and self.state["baselined"]:
                    free = p["capacity"] - p["member_count"]
                    for bot in self.rng.sample(NAMES, min(self.rng.randint(1, 2), max(free, 0))):
                        self.plan(4, 12, self.do_join, bot, p["id"])
                    log("bots", f"saw new table {p['id'][:8]} from a real user")
                continue
            lobby = self.req(host, "GET", f"/together/parties/{p['id']}/lobby")
            for seat in lobby["seats"]:
                m = seat["member"]
                if m and self.real(m["user_id"]) and self.first(f"welcome:{p['id']}:{m['user_id']}") and self.state["baselined"]:
                    others = [s["member"]["user_id"] for s in lobby["seats"] if s["member"] and not self.real(s["member"]["user_id"]) and s["member"]["user_id"] != self.ids[host]]
                    other = next((n for n in NAMES if self.ids[n] in others), None)
                    self.plan(2, 5, self.do_welcome, host, p["id"], WELCOME.format(n=m["display_name"]), other)
            self.watch(p["id"], [n for n in NAMES if self.ids[n] in [s["member"]["user_id"] for s in lobby["seats"] if s["member"]]])

    def poll_people(self):
        """Find new real accounts by username prefix search (no new endpoint); greet each one once."""
        for c in USERNAME_CHARS:
            for p in self.req(NAMES[0], "GET", f"/social/search?q={c}"):
                uid = p["user_id"]
                if not self.real(uid) or not self.first("person:" + uid):
                    continue
                first, second, follower = self.rng.sample(NAMES, 3)
                for bot in (first, second):
                    if self.first(f"greet:{bot}:{uid}"):
                        self.plan(15, 40, self.do_greet, bot, uid)
                if self.first(f"follow-new:{uid}"):
                    self.plan(15, 40, self.do_follow, follower, uid)
                log("bots", f"new user {uid[:8]} detected")

    def poll_table_chats(self):
        for pid, t in list(self.state["tables"].items()):
            try:
                bot = t["bots"][0]
                t["cid"] = t.get("cid") or self.req(bot, "GET", f"/together/parties/{pid}")["conversation_id"]
                cid = t["cid"]
                items = self.req(bot, "GET", f"/together/conversations/{cid}/messages")["items"]
            except ProvisionError:
                continue
            wm = self.state["tw"].get(cid)
            self.state["tw"][cid] = max([wm or 0] + [m["id"] for m in items])
            new = [m for m in items if wm is not None and m["id"] > wm and self.real(m["sender_id"]) and m["kind"] == "text"]
            if not new:
                continue
            recent = [x for x in self.state["replies"].get("table:" + cid, []) if x > self.clock() - TABLE_WINDOW]
            self.state["replies"]["table:" + cid] = recent
            if len(recent) >= TABLE_CAP:
                log(t["bots"][0], f"table reply cap reached in {cid[:8]}")
                continue
            recent.append(self.clock())
            self.plan(2, 5, self.do_table_reply, self.rng.choice(t["bots"]), cid, max(new, key=lambda m: m["id"]))

    def poll(self):
        start = time.time()
        self.poll_tables()  # tables first: they have the tightest reaction targets
        self.poll_table_chats()
        self.run_due()
        self.poll_feed()
        self.poll_notifications()
        if self.clock() >= self.next_people:
            self.next_people = self.clock() + 4
            self.poll_people()
        self.state["baselined"] = True
        if self.ambient and self.photos and self.ambient_posts < 10 and self.clock() >= self.next_ambient:
            if self.next_ambient:
                self.plan(0, 1, self.do_ambient, NAMES[0])
            self.next_ambient = self.clock() + self.rng.uniform(180, 360)
        if self.ambient and self.state["ambient_tables"] < TABLE_CAP_RUN and self.clock() >= self.next_table:
            if self.next_table:
                self.plan(0, 1, self.do_ambient_table, NAMES[0])
            # first table ~25 s after start so the explore list is alive early, then every 3-5 min
            self.next_table = self.clock() + (self.rng.uniform(180, 300) if self.next_table else 25)
        self.run_due()
        if time.time() - start > 2:
            log("bots", f"slow poll: {time.time() - start:.1f}s")

    def start(self):
        for bot in NAMES:
            self.login(bot)
        try:
            self.dishes = [d for off in (0, 100, 200) for d in
                           self.req(NAMES[0], "GET", f"/food/dishes?limit=100&offset={off}")["items"] if d["available"]]
        except ProvisionError:
            self.dishes = []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8000/api/v1")
    parser.add_argument("--no-ambient", action="store_true", help="do not make new posts on a timer")
    args = parser.parse_args(argv)
    if not CREDENTIALS.exists():
        print("BLOCKED: run scripts/seed_demo.py first (no .local/demo-accounts.json).")
        return 1
    try:
        bots = Bots(Api(args.api), load_passwords(), ambient=not args.no_ambient, photos=sorted(PHOTOS.glob("*.jpg")))
        bots.start()
        log("bots", "running; Ctrl+C to stop")
        while True:
            try:
                bots.poll()
            except ProvisionError as error:
                log("bots", f"poll failed: {error}")
            time.sleep(random.uniform(1, 2))
    except KeyboardInterrupt:
        bots.save()
        log("bots", "stopped")
        return 0
    except (ProvisionError, OSError, KeyError) as error:
        print("BLOCKED: " + str(error))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
