"""Assemble PNGs from render_compare.py into the Blender pilot contact sheet."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ITEMS = {
    'Top_hoodie': 'Hoodie',
    'Outer_varsity': 'Varsity jacket',
    'Bottom_pleated': 'Pleated skirt',
    'Shoes_sneakers': 'Sneakers',
    'Bottom_cargo': 'Cargo pants',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('renders', type=Path)
    args = parser.parse_args()
    tile, gap, header, row_label = 384, 8, 50, 34
    pitch = tile + gap
    sheet = Image.new('RGB', (8 * pitch + gap, header + len(ITEMS) * (pitch + row_label)), '#EDEBF2')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=19)
    columns = [(body, clip, variant) for body in ('boy', 'girl')
               for clip in ('Idle', 'Wave') for variant in ('before', 'after')]
    for col, (body, clip, variant) in enumerate(columns):
        x = gap + col * pitch
        draw.text((x + 10, 15), f'{body.title()}  /  {clip}  /  {variant.title()}',
                  fill='#302437', font=font)
    for row, (item, label) in enumerate(ITEMS.items()):
        y = header + row * (pitch + row_label)
        draw.text((gap + 10, y), label, fill='#302437', font=font)
        for col, (body, clip, variant) in enumerate(columns):
            path = args.renders / f'{item}-{body}-{clip}-{variant}.png'
            with Image.open(path) as rendered:
                image = rendered.convert('RGBA')
            card = Image.new('RGBA', image.size, '#D6CFDF')
            card.alpha_composite(image)
            sheet.paste(card.convert('RGB'), (gap + col * pitch, y + row_label))
    sheet.save(args.renders.parent / 'compare.png')


if __name__ == '__main__':
    main()
