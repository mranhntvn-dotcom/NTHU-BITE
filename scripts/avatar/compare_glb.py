"""Compare the avatar GLB contract and check the finished asset's budgets and skin."""
import argparse
from copy import deepcopy
from pathlib import Path

from blender.glb import Glb
from blender.hair_settings import HAIR_REVISION, NEW_HAIR, REBUILT_HAIR
from blender.settings import FINISH_REVISION, PILOTS
from build import MAX_BYTES, MAX_TRIANGLES


def contract(doc):
    return {
        'mesh names': [m['name'] for m in doc['meshes']],
        'material names': [m['name'] for m in doc['materials']],
        'joint names/order': [[doc['nodes'][i]['name'] for i in s['joints']] for s in doc['skins']],
        'animation clip names': [a['name'] for a in doc['animations']],
        'morph target names': [m.get('extras', {}).get('targetNames', []) for m in doc['meshes']],
        'mesh material slots': [[p.get('material') for p in m['primitives']]
                                for m in doc['meshes']],
    }


def differences(before, after):
    old, new = contract(before), contract(after)
    return [f'{field}: {value!r} -> {new[field]!r}'
            for field, value in old.items() if value != new[field]]


def validate_budget(size, triangles):
    if size > MAX_BYTES or triangles > MAX_TRIANGLES:
        raise ValueError(f'Asset budget exceeded: {size:,}/{MAX_BYTES:,} bytes, '
                         f'{triangles:,}/{MAX_TRIANGLES:,} triangles')


def validate_skin(joints, weights, joint_count):
    if not joints or len(joints) != len(weights):
        raise ValueError('Missing skin weights')
    for js, ws in zip(joints, weights, strict=True):
        if sum(ws) != 255 or min(ws) < 0 or min(js) < 0 or max(js) >= joint_count:
            raise ValueError(f'Invalid skin weights: {js}, {ws}')


def hair_additions(old, new):
    """Validate the new hidden skinned meshes and project out their appended nodes."""
    mesh_start, node_start = len(old['meshes']), len(old['nodes'])
    meshes, nodes = new['meshes'][mesh_start:], new['nodes'][node_start:]
    if tuple(mesh['name'] for mesh in meshes) != NEW_HAIR or len(nodes) != len(NEW_HAIR):
        raise ValueError('Expected exactly the two appended hair meshes and nodes')
    projected = {**new, 'meshes': new['meshes'][:mesh_start],
                 'nodes': deepcopy(new['nodes'][:node_start])}
    children = projected['nodes'][0]['children']
    expected_children = list(range(node_start, node_start + len(NEW_HAIR)))
    if children[-len(NEW_HAIR):] != expected_children:
        raise ValueError('New hair nodes are not appended to the avatar root')
    del children[-len(NEW_HAIR):]
    template = next(mesh for mesh in old['meshes'] if mesh['name'] == 'Hair_short')
    for index, (mesh, node) in enumerate(zip(meshes, nodes, strict=True), mesh_start):
        name = mesh['name']
        if node != {'name': name, 'mesh': index, 'skin': 0, 'extras': {'visible': False}}:
            raise ValueError(f'{name}: invalid hair node')
        if mesh['extras'] != template['extras'] or mesh['weights'] != template['weights']:
            raise ValueError(f'{name}: morph defaults or metadata changed')
        if len(mesh['primitives']) != 1:
            raise ValueError(f'{name}: expected one Hair primitive')
        primitive, = mesh['primitives']
        expected, = template['primitives']
        if (primitive['material'] != expected['material'] or primitive['mode'] != expected['mode']
                or primitive['attributes'].keys() != expected['attributes'].keys()
                or len(primitive['targets']) != len(expected['targets'])):
            raise ValueError(f'{name}: invalid Hair primitive layout')
    return projected


def check_passthrough(before, after, new, *, garments, hair):
    old = before.doc
    fields = ('nodes', 'scenes', 'scene', 'skins', 'animations',
              'materials', 'textures', 'samplers')
    for field in fields:
        if old[field] != new[field]:
            raise ValueError(f'{field} changed')
    for a, b in zip(old['images'], new['images'], strict=True):
        if (a.keys() != b.keys() or any(a[key] != b[key] for key in a if key != 'bufferView')
                or before.view(a['bufferView']) != after.view(b['bufferView'])):
            raise ValueError(f'Texture changed: {a["name"]}')

    untouched = {s['inverseBindMatrices'] for s in old['skins']}
    for animation in old['animations']:
        for sampler in animation['samplers']:
            untouched.update((sampler['input'], sampler['output']))
    for a, b in zip(old['meshes'], new['meshes'], strict=True):
        pilot = PILOTS.get(a['name']) if garments else None
        if a['extras'] != b['extras'] or a['weights'] != b['weights']:
            raise ValueError(f'{a["name"]}: morph defaults or metadata changed')
        for first, second in zip(a['primitives'], b['primitives'], strict=True):
            if first != second:
                raise ValueError(f'{a["name"]}: primitive layout changed')
            material = old['materials'][first['material']]['name']
            if pilot and material in pilot[2]:
                continue
            if hair and (a['name'] in REBUILT_HAIR or a['name'] in NEW_HAIR) and material == 'Hair':
                if before.payload(first['indices']) == after.payload(second['indices']):
                    raise ValueError(f'{a["name"]}: hair was not rebuilt')
                continue
            untouched.add(first['indices'])
            untouched.update(first['attributes'].values())
            untouched.update(target['POSITION'] for target in first['targets'])
    for index in untouched:
        if before.payload(index) != after.payload(index):
            raise ValueError(f'Unmodified geometry, rig or animation accessor changed: {index}')


def compare(before, after):
    old, new = before.doc, after.doc
    expected_asset = deepcopy(old['asset'])

    def stage(key, revision, previous=(None,)):
        first = old['asset'].get('extras', {}).get(key)
        second = new['asset'].get('extras', {}).get(key)
        if first in previous and second == revision:
            expected_asset.setdefault('extras', {})[key] = revision
            return True
        return False

    garments = stage('biteGarmentFinish', FINISH_REVISION)
    hair = stage('biteHairFinish', HAIR_REVISION, (None, 1))
    if new['asset'] != expected_asset:
        raise ValueError('Unexpected asset metadata or finishing revision')
    first_hair_pass = hair and old['asset'].get('extras', {}).get('biteHairFinish') is None
    projected = hair_additions(old, new) if first_hair_pass else new
    diffs = differences(old, projected)
    if diffs:
        raise ValueError('\n'.join(diffs))
    validate_budget(len(after.raw), after.triangles)
    check_passthrough(before, after, projected, garments=garments, hair=hair)
    for node in after.doc['nodes']:
        if 'mesh' not in node or 'skin' not in node:
            continue
        skin = after.doc['skins'][node['skin']]
        for p in after.doc['meshes'][node['mesh']]['primitives']:
            attrs = p['attributes']
            accessors = after.doc['accessors']
            count = accessors[attrs['POSITION']]['count']
            joint_id, weight_id = attrs.get('JOINTS_0'), attrs.get('WEIGHTS_0')
            if joint_id is None or weight_id is None:
                raise ValueError(f'{node["name"]}: missing skin attributes')
            weights = accessors[weight_id]
            if not weights.get('normalized') or weights['componentType'] != 5121:
                raise ValueError(f'{node["name"]}: expected normalized byte skin weights')
            vertex_accessors = [*attrs.values(), *(target['POSITION'] for target in p['targets'])]
            if any(accessors[i]['count'] != count for i in vertex_accessors):
                raise ValueError(f'{node["name"]}: mismatched vertex attribute or morph count')
            validate_skin(after.rows(joint_id), after.rows(weight_id), len(skin['joints']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    args = parser.parse_args()
    before, after = Glb(args.before), Glb(args.after)
    try:
        compare(before, after)
    except ValueError as error:
        parser.exit(1, f'{error}\n')
    print(f'{args.after.name}: contract matches, '
          f'{before.triangles:,} -> {after.triangles:,} triangles, '
          f'{len(before.raw):,} -> {len(after.raw):,} bytes')


if __name__ == '__main__':
    main()
