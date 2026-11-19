"""Lead pass: Ginzeng fried-rice crops (menu thumbnails ~140px tall), two re-cropped signboards, fill image paths."""
import csv
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
SRC = HERE.parents[1] / "Shuimu Docs"

ginzeng = Image.open(SRC / "8b3c6aa62a7caa22f36d27.jpg")
cols = [(30, 335), (342, 640), (645, 945), (955, 1255)]
boxes = [(x0, y0, x1, y1) for y0, y1 in [(328, 466), (582, 720)] for x0, x1 in cols]
names = ["雞肉炒飯", "牛肉炒飯", "蝦仁炒飯", "叉燒炒飯", "新加坡炒飯", "揚州炒飯", "好運炒飯", "素食炒飯"]

for slug, photo, box in [("fan-bing-bing", "dfbc732c33f6b3a8eae75.jpg", (130, 150, 1170, 340)),
                         ("rong-cheng", "7e1559b7196d9933c07c1.jpg", (245, 395, 990, 500))]:
    Image.open(SRC / photo).crop(box).save(HERE / f"images/shops/{slug}.jpg", quality=90)

path = HERE / "menu.csv"
with open(path, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
fields = list(rows[0])
crops = {r["store_name"]: r["slug"] for r in csv.DictReader(open(HERE / "images/shops/crops.csv", encoding="utf-8"))}
done = 0
for row in rows:
    slug = crops.get(row["store_name"])
    assert slug, f"no shop crop for {row['store_name']}"
    row["shop_image"] = f"images/shops/{slug}.jpg"
    if row["store_name_english"] == "Ginzeng" and row["source_photo"] == "8b3c6aa62a7caa22f36d27.jpg":
        index = next(i for i, n in enumerate(names) if row["ChineseName"].startswith(n))
        out = Path(f"images/dishes/ginzeng/{row['id']}-{row['EnglishName'].lower().replace(' + ', '-').replace(' ', '-')}.jpg")
        (HERE / out).parent.mkdir(parents=True, exist_ok=True)
        ginzeng.crop(boxes[index]).save(HERE / out, quality=90)
        row["dish_image"] = out.as_posix()
        done += 1
assert done == 8, done
with open(path, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
print("ginzeng crops:", done, "shop_image filled:", len(rows))
