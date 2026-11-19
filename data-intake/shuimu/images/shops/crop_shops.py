#!/usr/bin/env python3
"""
Crop script for Shuimu shop signboards and logos.
Outputs:
- data-intake/shuimu/images/shops/logos/<slug>.jpg (JPEG quality 90, no upscaling)
- data-intake/shuimu/images/shops/crops.csv
"""

import csv
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[3]
SOURCES_DIR = REPO_ROOT / 'Shuimu Docs'
OUTPUT_DIR = SCRIPT_DIR / "logos"  # shop images are storefront photos (work/storefronts.py)

# Map of photo index (1-based) to filename
PHOTOS = sorted(SOURCES_DIR.glob('*.jpg'))
assert len(PHOTOS) == 36, f"Expected 36 photos, found {len(PHOTOS)}"

# 12 shops with optimal source photos and tight bounding boxes with proper margins
SHOP_CROPS = [
    {
        'slug': 'sandwich-express',
        'store_name': 'Sandwich Express早午餐',
        'photo_idx': 1,
        'box': (380, 385, 930, 502),
        'note': "Signboard with sandwich mascot and 'Sandwich Express 早午餐'"
    },
    {
        'slug': 'han-zhan',
        'store_name': '韓棧鍋物',
        'photo_idx': 2,
        'box': (235, 238, 1045, 372),
        'note': "Storefront menu header '韓棧 鍋物' with Korean pot emblem"
    },
    {
        'slug': 'li-ze',
        'store_name': '利澤和食',
        'photo_idx': 8,
        'box': (0, 65, 1225, 350),
        'note': "3D golden storefront lettering '利澤和食'"
    },
    {
        'slug': 'yi-chuan-xiang',
        'store_name': '奕川香',
        'photo_idx': 27,
        'box': (325, 90, 840, 255),
        'note': "3D purple storefront lettering '奕川香'"
    },
    {
        'slug': 'xiang-ling',
        'store_name': '翔羚',
        'photo_idx': 26,
        'box': (280, 235, 770, 420),
        'note': "Circular bowl logo and 3D dark lettering '翔羚'"
    },
    {
        'slug': 'rong-cheng',
        'store_name': '蓉城吳抄手',
        'photo_idx': 18,
        'box': (230, 365, 1005, 515),
        'note': "3D red storefront lettering '蓉城吳抄手'"
    },
    {
        'slug': 'lian-hao',
        'store_name': '聯豪',
        'photo_idx': 17,
        'box': (330, 5, 660, 75),
        'note': "Menu header title '朕豪 · Menu'"
    },
    {
        'slug': 'ginzeng',
        'store_name': 'Ginzeng',
        'photo_idx': 19,
        'box': (205, 160, 600, 290),
        'note': "Official brand logo with orange takeout box emblem and 'Ginzeng ASIAN CUISINE'"
    },
    {
        'slug': 'chosen',
        'store_name': '丘森',
        'photo_idx': 28,
        'box': (295, 20, 660, 390),
        'note': "Gold circular brand emblem '丘森 Cho Sen'"
    },
    {
        'slug': 'fan-bing-bing',
        'store_name': '飯冰冰手作甜品',
        'photo_idx': 34,
        'box': (110, 130, 1210, 355),
        'note': "Full signboard with red circular '飯' logo and '冰冰手作甜品' lettering"
    },
    {
        'slug': 'a-hua',
        'store_name': 'A華加湯滷味',
        'photo_idx': 33,
        'box': (265, 135, 720, 275),
        'note': "Storefront signage 'A華 加湯滷味' with spoon logo"
    },
    {
        'slug': 'four-seas',
        'store_name': '四海遊龍',
        'photo_idx': 21,
        'box': (390, 210, 1035, 380),
        'note': "3D orange storefront lettering '四海遊龍'"
    },
]

def main():
    csv_rows = []
    print("==================================================")
    print("Cropping Shuimu shop signboards and logos...")
    print("==================================================")
    
    for item in SHOP_CROPS:
        slug = item['slug']
        store_name = item['store_name']
        photo_idx = item['photo_idx']
        source_path = PHOTOS[photo_idx - 1]
        source_filename = source_path.name
        left, top, right, bottom = item['box']
        note = item['note']
        
        with Image.open(source_path) as im:
            assert 0 <= left < right <= im.width, f"Invalid x bounds for {slug}"
            assert 0 <= top < bottom <= im.height, f"Invalid y bounds for {slug}"
            
            cropped = im.crop((left, top, right, bottom)).convert('RGB')
            out_filename = f"{slug}.jpg"
            out_path = OUTPUT_DIR / out_filename
            cropped.save(out_path, format='JPEG', quality=90)
            
            w, h = cropped.size
            print(f"[{slug:18s}] Cropped from {source_filename} ({w}x{h} px) -> {out_filename}")
            
        csv_rows.append({
            'slug': slug,
            'store_name': store_name,
            'source_photo': source_filename,
            'left': left,
            'top': top,
            'right': right,
            'bottom': bottom,
            'note': note
        })
        
    # Write crops.csv
    csv_path = OUTPUT_DIR / 'crops.csv'
    fieldnames = ['slug', 'store_name', 'source_photo', 'left', 'top', 'right', 'bottom', 'note']
    with open(csv_path, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)
        
    print(f"\nSuccessfully wrote {csv_path} with {len(csv_rows)} rows!")

if __name__ == '__main__':
    main()
