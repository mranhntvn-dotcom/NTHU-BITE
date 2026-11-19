"""Offline tests for demo_bots.py with a fake API (no network)."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import demo_bots as db  # noqa: E402

REAL = "real-1"


class Fake:
    def __init__(self):
        self.bibi_fail = False
        self.calls, self.post_owner, self.notes, self.parties, self.msgs = [], REAL, [], [], []

    def call(self, method, path, body=None, token=None, ok=None):
        self.calls.append((method, path, body))
        p = path.split("?")[0]
        if p == "/auth/login":
            u = body["username"]
            return 200, {"access_token": "t-" + u, "user": {"id": "id-" + u, "display_name": u}}
        if p == "/social/feed":
            return 200, {"items": [{"id": "p1", "owner_id": self.post_owner, "purpose": "blog", "caption": "c"},
                                   {"id": "p2", "owner_id": "id-demo.linh", "purpose": "blog", "caption": "c"}]}
        if p == "/notifications":
            return 200, {"items": self.notes if token == "t-demo.linh" else [], "watermark": 5}
        if p == "/together/parties":
            return 200, {"items": self.parties}
        if p == "/food/bibi":
            self.bibi_calls = getattr(self, "bibi_calls", 0) + 1
            if self.bibi_fail:
                return 500, {}
            return 200, {"dishes": [{"name": "Spicy Ramen", "price_twd": 85, "canteen": {"name": "Shuimu · x"}}]}
        if p == "/food/dishes":
            return 200, {"items": [{"name": "Noodles", "price_twd": 70, "canteen": {"name": "Fengyun · x"}}]}
        if p.startswith("/together/conversations/") and p.endswith("/messages") and method == "GET":
            return 200, {"items": self.msgs}
        if p.startswith("/together/conversations/") and method == "GET":
            return 200, {"kind": "direct", "request": None}
        if p.startswith("/together/parties/") and method == "GET":
            return 200, {"joined": False, "joinable": True, "member_count": 1, "capacity": 3, "conversation_id": "c9"}
        return 200, {}

    def posts(self, method, needle):
        return [c for c in self.calls if c[0] == method and needle in c[1]]


def make(tmp_path, api):
    clock = [1000.0]
    bots = db.Bots(api, {n: "pw" for n in db.NAMES}, tmp_path / "s.json", random.Random(1), lambda: clock[0], ambient=False)
    for n in db.NAMES:
        bots.login(n)
    bots.clock_box = clock
    return bots


def advance(bots, secs=60):
    bots.clock_box[0] += secs
    bots.run_due()


def test_reacts_to_real_post_only_and_never_twice(tmp_path):
    api = Fake()
    bots = make(tmp_path, api)
    bots.poll()  # baseline: existing post p1 is ignored
    advance(bots)
    assert not api.posts("POST", "/like")
    api.post_owner = "real-2"  # a new real user's post appears under the same feed id? use new id below
    bots.seen.discard("post:p1")
    bots.poll()
    advance(bots)
    likes = api.posts("POST", "/like")
    assert 2 <= len(likes) <= 4 and all("p1" in c[1] for c in likes)
    assert 1 <= len(api.posts("POST", "/comments")) <= 2
    n = len(api.calls)
    bots.poll()
    advance(bots)
    assert not [c for c in api.calls[n:] if c[0] == "POST"]
    again = db.Bots(api, {x: "pw" for x in db.NAMES}, tmp_path / "s.json", random.Random(2), lambda: 5000.0, ambient=False)
    assert "post:p1" in again.seen and again.state["baselined"]  # restart keeps memory


def test_dm_one_reply_and_hourly_cap(tmp_path):
    api = Fake()
    bots = make(tmp_path, api)
    bots.poll()
    for i in range(8):
        api.notes = [{"id": 10 + i, "kind": "message", "target_id": "cv", "actor_name": "r"}]
        api.msgs = [{"id": 100 + i, "kind": "text", "sender_id": REAL, "sender_name": "r", "text": "hi under 80 NT$ noodles?"}]
        bots.poll()
        advance(bots)
    sent = api.posts("POST", "/messages")
    assert len(sent) == db.REPLY_CAP
    assert "Spicy Ramen" in sent[0][2]["text"]
    bots.poll()  # same message again never triggers a second reply
    assert len(api.posts("POST", "/messages")) == db.REPLY_CAP


def test_dm_ignores_demo_senders(tmp_path):
    api = Fake()
    bots = make(tmp_path, api)
    bots.poll()
    api.notes = [{"id": 20, "kind": "message", "target_id": "cv", "actor_name": "x"}]
    api.msgs = [{"id": 1, "kind": "text", "sender_id": "id-demo.minh", "sender_name": "m", "text": "hello"}]
    bots.poll()
    advance(bots)
    assert not api.posts("POST", "/messages")


def test_table_join_respects_seats(tmp_path):
    api = Fake()
    bots = make(tmp_path, api)
    api.parties = []
    bots.poll()
    api.parties = [{"id": "t1", "host_name": "someone", "member_count": 2, "capacity": 3}]
    bots.poll()
    advance(bots, 60)
    advance(bots, 60)
    assert len(api.posts("POST", "/join")) == 1  # one seat left
    assert len(api.posts("POST", "/messages")) == 1


def test_parse_request():
    assert db.parse_request("anything under 90 NT$ with noodles?") == (90, "noodle", True)
    assert db.parse_request("good morning")[2] is False


def test_bibi_pick_cached_and_fallback(tmp_path):
    api = Fake()
    bots = make(tmp_path, api)
    bots.dishes = [{"name": "Random Dish", "price_twd": 50, "canteen": {"name": "Fengyun · x"}}]
    a = bots.answer_text("demo.linh", "Any spicy noodles under 100 NT$?")
    b = bots.answer_text("demo.kai", "Any spicy noodles under 100 NT$?")
    assert "Spicy Ramen" in a and "Spicy Ramen" in b and api.bibi_calls == 1
    api.bibi_fail = True
    assert "Random Dish" in bots.answer_text("demo.linh", "another question")
    reply = bots.reply_text("demo.linh", "noodles under 80?", "r", first=True)
    assert "Noodles" in reply and "demo account" in reply  # fallback dish list, greeting once


def test_scheduled_actions_never_crash_the_loop(tmp_path):
    bots = make(tmp_path, Fake())
    bots.plan(0, 0, bots.do_ambient, db.NAMES[0])  # the shape poll() schedules ambient posts with
    bots.plan(0, 0, lambda _bot: 1 / 0, db.NAMES[0])  # an unexpected bug is logged, not raised
    advance(bots, 1)
    assert not bots.queue
