"""Download licence-safe food photos from Wikimedia Commons for the demo seed.

Photos go to backend/data/demo-photos/ (git-ignored) with a CREDITS.md. If the
network is unavailable, simple coloured placeholders are generated instead.
"""
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PHOTO_DIR = ROOT / "backend" / "data" / "demo-photos"
API = "https://commons.wikimedia.org/w/api.php"
UA = "campus-food-demo-seed/0.1 (local demo script; Wikimedia Commons API client)"
QUERIES = ["beef noodle soup", "lu rou fan", "bubble tea", "dumplings", "bento",
           "Taiwanese food", "fried rice", "hot pot", "tea egg", "scallion pancake"]
OK_LICENCES = ("cc0", "public domain", "cc by", "cc by-sa")  # matched on the whole normalised name
TARGET = 24


def licence_ok(name):
    """Accept CC0, Public domain, CC BY and CC BY-SA (any version); reject NC/ND and the rest."""
    text = re.sub(r"[\s_]+", " ", (name or "").strip().lower())
    if "nc" in text.split() or "nd" in text.split():
        return False
    if text.startswith(("cc0", "public domain", "pd")):
        return True
    return bool(re.match(r"^cc by(-sa)?( \d+(\.\d+)?)?( [a-z]{2,3})?$", text))


def strip_html(value):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", value or "")).strip()


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": UA})
    for wait in (15, 30, 60, None):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code != 429 or wait is None:
                raise
            time.sleep(wait)  # Commons asks clients to back off when rate limited


def search(query):
    params = {"action": "query", "generator": "search", "gsrsearch": query, "gsrnamespace": 6,
              "gsrlimit": 12, "prop": "imageinfo", "iiprop": "url|mime|extmetadata",
              "iiurlwidth": 1280, "format": "json", "formatversion": 2}
    data = json.loads(fetch(API + "?" + urllib.parse.urlencode(params)))
    return data.get("query", {}).get("pages", [])


def candidate(page):
    info = (page.get("imageinfo") or [{}])[0]
    meta = info.get("extmetadata") or {}
    licence = (meta.get("LicenseShortName") or {}).get("value", "")
    if info.get("mime") != "image/jpeg" or not info.get("thumburl") or not licence_ok(licence):
        return None
    return {"title": page["title"].removeprefix("File:"), "url": info["thumburl"],
            "author": strip_html((meta.get("Artist") or {}).get("value", "")) or "Unknown",
            "licence": licence, "source": info.get("descriptionurl", "")}


def placeholders(count=TARGET):
    from PIL import Image, ImageDraw
    palette = [(224, 122, 95), (242, 204, 143), (129, 178, 154), (244, 162, 97),
               (233, 196, 106), (168, 218, 220), (230, 57, 70), (188, 108, 37)]
    for i in range(count):
        image = Image.new("RGB", (960, 720), palette[i % len(palette)])
        draw = ImageDraw.Draw(image)
        draw.ellipse((220, 120, 740, 600), fill=palette[(i + 3) % len(palette)])
        draw.ellipse((330, 230, 630, 490), fill=palette[(i + 5) % len(palette)])
        image.save(PHOTO_DIR / f"placeholder-{i + 1:02d}.jpg", quality=85)


def main():
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    credits, seen = [], set()
    try:
        for query in QUERIES:
            for page in search(query):
                item = candidate(page)
                if not item or item["title"] in seen or len(credits) >= TARGET:
                    continue
                seen.add(item["title"])
                name = f"food-{len(credits) + 1:02d}.jpg"
                (PHOTO_DIR / name).write_bytes(fetch(item["url"]))
                credits.append({"file": name, **item})
                time.sleep(2)  # be polite to Commons
            if len(credits) >= TARGET:
                break
    except OSError as error:
        print(f"Network problem ({error}); {len(credits)} photos downloaded.", file=sys.stderr)
    if not credits:
        print("Wikimedia unavailable: generating coloured placeholder images instead.")
        placeholders()
        return 0
    lines = ["# Demo photo credits", "", "Downloaded from Wikimedia Commons for local demo data only.", ""]
    for c in credits:
        lines.append(f"- `{c['file']}` - {c['title']} - by {c['author']} - {c['licence']} - {c['source']}")
    (PHOTO_DIR / "CREDITS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Downloaded {len(credits)} photos to {PHOTO_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
