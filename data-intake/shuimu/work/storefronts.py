"""Shop images = whole storefront photo; tight signboard crops are kept as logos/."""
import csv
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SRC = HERE.parents[1] / "Shuimu Docs"
SHOPS = HERE / "images/shops"
# Crop boxes cut away every person (customers, staff, passers-by) visible in the photo.
NO_PEOPLE = {'xiang-ling': (0, 0, 1280, 880), 'sandwich-express': (0, 0, 1280, 740), 'han-zhan': (0, 0, 1280, 860), 'li-ze': (0, 0, 1280, 590), 'yi-chuan-xiang': (0, 0, 1280, 500), 'rong-cheng': (0, 0, 1280, 900), 'a-hua': (0, 0, 1280, 500), 'four-seas': (0, 0, 1280, 600)}
PICKS = [  # slug, photo, note
    ("sandwich-express", "00c2e046a09c20c2798d34.jpg", "storefront"),
    ("han-zhan", "7f154a830a598a07d3482.jpg", "storefront"),
    ("li-ze", "6d88f015b0cf309169de20.jpg", "storefront"),
    ("yi-chuan-xiang", "c13543a7037d8323da6c22.jpg", "storefront"),
    ("xiang-ling", "bc7eaae6ea3c6a62332d29.jpg", "storefront"),
    ("rong-cheng", "7e1559b7196d9933c07c1.jpg", "storefront"),
    ("fan-bing-bing", "dfbc732c33f6b3a8eae75.jpg", "storefront"),
    ("a-hua", "dbbfcc238cf90ca755e814.jpg", "storefront"),
    ("four-seas", "837ff2ecb23632686b2717.jpg", "storefront"),
    ("ginzeng", "7e9a7e003edabe84e7cb31.jpg", "menu board only; storefront photo needed"),
    ("chosen", "c240a0c4e01e6040390f25.jpg", "menu board only; storefront photo needed"),
    ("lian-hao", "7ccc61592183a1ddf8926.jpg", "menu board only; storefront photo needed"),
]
(SHOPS / "logos").mkdir(exist_ok=True)
for slug, photo, _ in PICKS:
    logo = SHOPS / "logos" / f"{slug}.jpg"
    if not logo.exists():
        (SHOPS / f"{slug}.jpg").replace(logo)
    with Image.open(SRC / photo) as image:
        box = NO_PEOPLE.get(slug, (0, 0, *image.size))
        image.convert("RGB").crop(box).save(SHOPS / f"{slug}.jpg", quality=90)  # re-encode drops EXIF/GPS
with open(SHOPS / "storefronts.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["slug", "source_photo", "note", "crop_box"])
    writer.writerows([*pick, " ".join(map(str, NO_PEOPLE.get(pick[0], ())))] for pick in PICKS)
print(len(PICKS), "storefronts written")
