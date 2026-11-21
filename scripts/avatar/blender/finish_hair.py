"""Bake the selected hair meshes while retaining all original non-hair GLB data."""
import sys
from copy import deepcopy
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blender.glb import Glb, repack  # noqa: E402
from blender.hair_locks import Hair  # noqa: E402
from blender.hair_settings import HAIR_REVISION, NEW_HAIR, REBUILT_HAIR  # noqa: E402
from blender.hair_styles import STYLES  # noqa: E402
from rig import Body  # noqa: E402
from writer import Writer  # noqa: E402


def bake(source_path, dest_path, body_name):
    source = Glb(source_path)
    doc = source.doc
    if doc['nodes'][0]['name'] != f'bite_avatar_{body_name}':
        raise ValueError(f'{source_path}: unexpected base body for {body_name} hair')
    writer = Writer(Body(body_name), '')
    writer.doc = deepcopy(doc)
    original = {mesh['name']: mesh for mesh in doc['meshes']}

    def append(name):
        style = name.removeprefix('Hair_')
        hair = Hair(writer.body, style)
        STYLES[style](hair)
        writer.mesh(name, [('Hair', hair.bake(name))])
        primitive, = writer.doc['meshes'][-1]['primitives']
        return primitive

    accessors = writer.doc['accessors']
    for name in sorted((REBUILT_HAIR | set(NEW_HAIR)) & original.keys()):
        new = append(name)
        writer.doc['meshes'].pop()
        writer.doc['nodes'].pop()
        writer.doc['nodes'][0]['children'].pop()
        old = original[name]['primitives'][0]
        if doc['materials'][old['material']]['name'] != 'Hair':
            raise ValueError(f'{name}: expected Hair in the first slot')
        for key, index in old['attributes'].items():
            accessors[index] = accessors[new['attributes'][key]]
        accessors[old['indices']] = accessors[new['indices']]
        for first, second in zip(old['targets'], new['targets'], strict=True):
            accessors[first['POSITION']] = accessors[second['POSITION']]
    del accessors[len(doc['accessors']):]
    for name in NEW_HAIR:
        if name not in original:
            append(name)
    writer.doc['asset'].setdefault('extras', {})['biteHairFinish'] = HAIR_REVISION
    Path(dest_path).write_bytes(repack(source, writer))


if __name__ == '__main__':
    bake(*sys.argv[sys.argv.index('--') + 1:])
