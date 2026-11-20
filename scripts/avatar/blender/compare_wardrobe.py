"""Check the three wardrobe additions and compare all existing GLB payloads."""
import argparse
import sys
from copy import copy, deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blender.wardrobe_settings import NEW_ITEMS, WARDROBE_REVISION  # noqa: E402
from compare_glb import Glb, compare  # noqa: E402
from writer import MORPHS  # noqa: E402


def compare_wardrobe(before, after):
    old, new = before.doc, after.doc
    projected = copy(after)
    projected.doc = {**new, 'asset': deepcopy(new['asset']), 'nodes': deepcopy(new['nodes'])}
    extras = projected.doc['asset']['extras']
    if extras.pop('biteWardrobeFinish', None) != WARDROBE_REVISION:
        raise ValueError('Missing wardrobe revision')
    if not extras and 'extras' not in old['asset']:
        del projected.doc['asset']['extras']
    for field, expected in (
        ('meshes', tuple(NEW_ITEMS)),
        ('materials', tuple(mat for materials in NEW_ITEMS.values() for mat in materials)),
    ):
        length = len(new[field]) - len(expected)
        if tuple(entry['name'] for entry in new[field][length:]) != expected:
            raise ValueError(f'Unexpected appended {field}')
        projected.doc[field] = new[field][:length]
    nodes = projected.doc['nodes']
    children = nodes[0]['children']
    item_count = len(NEW_ITEMS)
    node_start, mesh_start = len(nodes) - item_count, len(projected.doc['meshes'])
    if children[-item_count:] != list(range(node_start, len(nodes))):
        raise ValueError('New wardrobe nodes must be appended to the avatar root')
    appended = zip(NEW_ITEMS.items(), new['meshes'][mesh_start:], nodes[node_start:], strict=True)
    for i, ((name, materials), mesh, node) in enumerate(appended, mesh_start):
        if node != {'name': name, 'mesh': i, 'skin': 0, 'extras': {'visible': False}}:
            raise ValueError(f'{name}: invalid wardrobe node')
        if mesh['extras'] != {'targetNames': MORPHS} or mesh['weights'] != [.5] * len(MORPHS):
            raise ValueError(f'{name}: invalid morph layout')
        slots = tuple(new['materials'][p['material']]['name'] for p in mesh['primitives'])
        if slots != tuple(materials):
            raise ValueError(f'{name}: incorrect material slots')
        for p in mesh['primitives']:
            count = new['accessors'][p['attributes']['POSITION']]['count']
            faces = after.rows(p['indices'])
            if (p['mode'] != 4 or len(p['targets']) != len(MORPHS)
                    or not faces or len(faces) % 3 or any(i < 0 or i >= count for (i,) in faces)):
                raise ValueError(f'{name}: invalid mesh primitive')
    del children[-item_count:]
    del nodes[node_start:]

    compare(before, projected)
    compare(after, after)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    args = parser.parse_args()
    before, after = Glb(args.before), Glb(args.after)
    try:
        compare_wardrobe(before, after)
    except ValueError as error:
        parser.exit(1, f'{error}\n')
    print(f'{args.after.name}: compare_glb passed with three wardrobe additions, '
          f'{before.triangles:,} -> {after.triangles:,} triangles, '
          f'{len(before.raw):,} -> {len(after.raw):,} bytes')


if __name__ == '__main__':
    main()
