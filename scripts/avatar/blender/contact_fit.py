"""Assemble the fit review sheet and pack the three rendered catalog icons."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

EXISTING = {
    'tee': 'T-shirt and wide trousers',
    'shirt': 'Shirt, tie and tailored blazer',
    'hoodie': 'Hoodie and cargo trousers',
    'stripe': 'Striped knit and straight trousers',
    'cardigan': 'Cardigan with shorts / ruffle skirt',
    'varsity': 'Varsity jacket and shorts',
}
NEW = {'nthu_puffer': 'NTHU puffer jacket', 'bubble_tea_beanie': 'Bubble-tea beanie',
       'chef_apron': 'Chef apron set'}


def contact_sheet(source):
    tile, gap, header, label = 320, 8, 42, 30
    pitch = tile + gap
    columns = [(body, clip) for body in ('boy', 'girl') for clip in ('Idle', 'Wave')]
    sheet = Image.new('RGB', (8 * pitch + gap, header * 2 + 9 * (pitch + label)), '#EDE8F2')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=19)
    ink = '#302437'

    def cell(x, y, key, body, clip, variant):
        with Image.open(source / f'{key}-{body}-{clip}-{variant}.png') as raw:
            image = raw.convert('RGBA')
        background = Image.new('RGBA', image.size, '#D9D3E4')
        background.alpha_composite(image)
        sheet.paste(background.convert('RGB'), (x, y + label))

    for col, (body, clip) in enumerate(columns):
        for i, variant in enumerate(('before', 'after')):
            x = gap + (col * 2 + i) * pitch
            draw.text((x + 10, 12), f'{body.title()} / {clip} / {variant.title()}', fill=ink, font=font)
    for row, (key, title) in enumerate(EXISTING.items()):
        y = header + row * (pitch + label)
        draw.text((gap + 10, y), title, fill=ink, font=font)
        for col, (body, clip) in enumerate(columns):
            for i, variant in enumerate(('before', 'after')):
                cell(gap + (col * 2 + i) * pitch, y, key, body, clip, variant)

    start = header + len(EXISTING) * (pitch + label)
    for col, (body, clip) in enumerate(columns):
        x = gap + col * pitch * 2 + pitch // 2
        draw.text((x + 10, start + 12), f'{body.title()} / {clip}', fill=ink, font=font)
    for row, (key, title) in enumerate(NEW.items()):
        y = start + header + row * (pitch + label)
        draw.text((gap + 10, y), title, fill=ink, font=font)
        for col, (body, clip) in enumerate(columns):
            cell(gap + col * pitch * 2 + pitch // 2, y, key, body, clip, 'after')
    sheet.save(source.parent / 'compare.png')


def pack_icons(source, icons):
    for name in NEW:
        filename = f'item_{name}.png'
        with Image.open(source / filename) as raw:
            icon = raw.convert('RGBA').resize((256, 256), Image.Resampling.LANCZOS)
        path = icons / filename
        icon.quantize(colors=192, method=Image.Quantize.FASTOCTREE).save(path, optimize=True)
        if path.stat().st_size > 40 * 1024:
            raise ValueError(f'{filename} exceeds the 40 KiB budget')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('renders', type=Path)
    parser.add_argument('--icons', type=Path)
    args = parser.parse_args()
    contact_sheet(args.renders)
    if args.icons:
        pack_icons(args.renders, args.icons)


if __name__ == '__main__':
    main()
