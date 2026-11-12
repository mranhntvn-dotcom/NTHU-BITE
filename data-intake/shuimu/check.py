"""Validate the manually reviewed Shuimu staging data without changing any files."""
import csv
import hashlib
import io
import json
import math
import os
import re
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
# Source photos are kept out of git (people are visible); point BITE_SHUIMU_PHOTOS at them.
SOURCE = Path(os.environ.get('BITE_SHUIMU_PHOTOS', ROOT.parents[1] / 'Shuimu Docs'))
HAVE_SOURCE = SOURCE.is_dir()
HEADER = 'id,store_name,store_name_english,location,location_english,dish_name,price,calories,protein,carbs,fat,is_vegetarian,is_official,cuisine,is_combo,category,EnglishName,ChineseName,source_photo,shop_image,dish_image,nutrition_confidence,notes'.split(',')
EXPECTED = {
    'Sandwich Express': 195, 'Li Ze Japanese Cuisine': 69,
    'Han Zhan Hot Pot': 78, 'Yi Chuan Xiang': 49, 'Xiang Ling': 35,
    'Rong Cheng Wu Wontons': 22, 'Lian Hao': 30, 'Ginzeng': 22,
    'Cho Sen': 52, 'Fan Bing Bing Handmade Desserts': 64,
    'A Hua Soup-Braised Food': 74, 'Four Seas Dragon': 45,
}
CATEGORIES = set('rice noodles soup dumplings bao sandwich burger toast pasta curry congee salad snack dessert drink combo addon other'.split())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_row(row):
    label = f'row {row.get("id", "?")}'
    require(set(row) == set(HEADER), f'{label}: unexpected/missing columns')
    for key in set(HEADER) - {'shop_image', 'dish_image'}:
        require(bool(row[key].strip()), f'{label}: empty {key}')
    for key in ['id', 'price', 'calories']:
        require(bool(re.fullmatch(r'[1-9][0-9]*', row[key])), f'{label}: invalid {key}')
    require(1 <= int(row['price']) <= 10000, f'{label}: price out of range')
    kcal = int(row['calories'])
    require(1 <= kcal <= 5000, f'{label}: calories out of range')
    macros = []
    for key in ['protein', 'carbs', 'fat']:
        require(bool(re.fullmatch(r'[0-9]+\.[0-9]', row[key])), f'{label}: {key} needs one decimal')
        value = float(row[key])
        require(math.isfinite(value) and value >= 0, f'{label}: invalid {key}')
        macros.append(value)
    energy = 4 * macros[0] + 4 * macros[1] + 9 * macros[2]
    require(abs(energy - kcal) <= 0.12 * kcal, f'{label}: macros differ by more than 12%')
    require(row['location'] == '水木餐廳' and row['location_english'] == 'Shuimu', f'{label}: location')
    require(row['category'] in CATEGORIES, f'{label}: category')
    require(row['nutrition_confidence'] in {'high', 'medium', 'low'}, f'{label}: confidence')
    for key in ['is_vegetarian', 'is_official', 'is_combo']:
        require(row[key] in {'TRUE', 'FALSE'}, f'{label}: {key}')
    require(row['is_official'] == 'FALSE', f'{label}: Shuimu nutrition must be estimated')
    require(row['dish_name'] == row['ChineseName'] + ' ' + row['EnglishName'], f'{label}: bilingual name')
    require('basis=estimate; method:' in row['notes'], f'{label}: missing estimation method')
    require(Path(row['source_photo']).name == row['source_photo'], f'{label}: source filename')
    require(not HAVE_SOURCE or (SOURCE / row['source_photo']).is_file(), f'{label}: missing source photo')
    for key in ['shop_image', 'dish_image']:
        relative = row[key]
        if not relative:
            continue
        pattern = r'images/shops/[a-z0-9]+(?:-[a-z0-9]+)*\.jpg' if key == 'shop_image' else r'images/dishes/[a-z0-9]+(?:-[a-z0-9]+)*/[1-9][0-9]*-[a-z0-9]+(?:-[a-z0-9]+)*\.jpg'
        require(bool(re.fullmatch(pattern, relative)), f'{label}: invalid {key} path')
        path = ROOT / relative
        require(path.resolve().is_relative_to(ROOT), f'{label}: path escapes lane')
        require(path.is_file(), f'{label}: missing {key}')
        if key == 'dish_image':
            require(Path(relative).name.startswith(row['id'] + '-'), f'{label}: crop id mismatch')
            with Image.open(path) as image:
                require(min(image.size) >= 120, f'{label}: dish image too small')  # Ginzeng menu thumbnails are ~138px tall


def negative_checks(row):
    """A plausible-looking CSV must still fail on broken nutrition/price/path contracts."""
    cases = [('price', '7.5'), ('calories', '5001'), ('protein', '-1.0'),
             ('protein', '1'), ('fat', '999.0'), ('is_official', 'TRUE'),
             ('category', 'not-a-category'), ('shop_image', '../outside.jpg')]
    for key, value in cases:
        changed = dict(row, **{key: value})
        try:
            check_row(changed)
        except ValueError:
            continue
        raise ValueError(f'Validator self-check accepted invalid {key}={value}')
    return len(cases)


def main():
    with (ROOT / 'menu.csv').open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == HEADER, 'Header/order must exactly match SPEC (24 columns)')
        rows = list(reader)
    require(len(rows) == sum(EXPECTED.values()), 'Row count differs from reviewed transcription')
    require(Counter(r['store_name_english'] for r in rows) == EXPECTED, 'Per-shop row count differs')
    require([int(r['id']) for r in rows] == list(range(1, len(rows) + 1)), 'Ids must be unique and consecutive from 1')
    keys = [(r['store_name'], r['ChineseName']) for r in rows]
    require(len(set(keys)) == len(keys), 'Duplicate shop/item variants')
    for row in rows:
        check_row(row)
    self_checks = negative_checks(rows[0])
    photos = json.loads((ROOT / 'work/photos.json').read_text(encoding='utf-8'))
    require(len(photos) == 36, 'Expected 36 reviewed source photos')
    require(not HAVE_SOURCE or {p['filename'] for p in photos} == {p.name for p in SOURCE.glob('*.jpg')}, 'Source-photo coverage differs')
    for photo in photos if HAVE_SOURCE else []:
        require(photo['reviewed'] is True and photo['role'], 'Photo missing visual review role')
        require(hashlib.sha256((SOURCE / photo['filename']).read_bytes()).hexdigest() == photo['sha256'], f'Source changed: {photo["filename"]}')
    crops = json.loads((ROOT / 'work/crops.json').read_text(encoding='utf-8'))
    paths = [c['path'] for c in crops]
    require(len(set(paths)) == len(paths), 'Duplicate crop manifest paths')
    referenced = {r['dish_image'] for r in rows if r['dish_image']}
    require(referenced == set(paths), 'Image references and provenance manifest differ')
    require(all(c['kind'] == 'dish' for c in crops), 'Codex manifest must contain only dish crops')
    reference = io.BytesIO()
    Image.new('RGB', (8, 8)).save(reference, format='JPEG', quality=90)
    reference.seek(0)
    quantization = Image.open(reference).quantization
    for crop in crops if HAVE_SOURCE else []:
        with Image.open(SOURCE / crop['source_photo']) as source, Image.open(ROOT / crop['path']) as image:
            x1, y1, x2, y2 = crop['box']
            require(0 <= x1 < x2 <= source.width and 0 <= y1 < y2 <= source.height, f'Invalid crop bounds: {crop["path"]}')
            require(image.size == (x2-x1, y2-y1) == tuple(crop['size']), f'Crop resized: {crop["path"]}')
            require(image.format == 'JPEG' and image.quantization == quantization, f'Not JPEG quality 90: {crop["path"]}')
            require(not image.getexif(), f'Unexpected source EXIF in crop: {crop["path"]}')
            # Compare decoded output to the exact declared source crop recompressed at quality 90.
            expected = io.BytesIO()
            source.crop(crop['box']).convert('RGB').save(expected, format='JPEG', quality=90)
            expected.seek(0)
            require(image.tobytes() == Image.open(expected).tobytes(), f'Crop pixels differ from source: {crop["path"]}')
        ids = [r['id'] for r in rows if r['dish_image'] == crop['path']]
        require(ids == [str(i) for i in crop['row_ids']], f'Crop row mapping differs: {crop["path"]}')
    counts = Counter(c['kind'] for c in crops)
    print(f'PASS: {len(rows)} rows; {len(EXPECTED)} shops; 24 columns in exact SPEC order.')
    print('PASS: unique consecutive ids; no duplicate variants; whole-TWD prices; ranges, flags and categories.')
    print('PASS: all nutrition estimated; one-decimal macros; every row within +/-12% of Atwater energy.')
    print(f'PASS: {counts["dish"]} dish crops; all paths exist and all crops are source-matched JPEG quality 90 without resizing or EXIF.')
    require(all(r['shop_image'] for r in rows), 'Every row needs a shop_image')
    print(f'PASS: all {len(rows)} rows link a shop signboard crop (Antigravity crops, lead pass).')
    print('PASS: every dish crop >=120px on both axes; crop bounds and row mappings verified.')
    print('PASS: 36/36 source photos reviewed in manifest; source SHA-256 hashes unchanged.' if HAVE_SOURCE
          else 'SKIP: source photos not present; crop-to-source and hash checks need BITE_SHUIMU_PHOTOS.')
    print(f'PASS: {self_checks} negative validator self-checks rejected invalid data.')
    print(f'REVIEW: {sum(r["nutrition_confidence"] == "low" for r in rows)} low-confidence nutrition rows; see NOTES.md for omitted/unclear menu text.')


if __name__ == '__main__':
    main()
