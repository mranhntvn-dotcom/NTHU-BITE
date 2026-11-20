"""Bake the three original campus wardrobe additions."""
import sys
from copy import deepcopy
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blender.glb import Glb, repack  # noqa: E402
from blender.wardrobe_items import apron, beanie, puffer  # noqa: E402
from blender.wardrobe_settings import NEW_ITEMS, WARDROBE_REVISION  # noqa: E402
from garments import Fit  # noqa: E402
from rig import Body  # noqa: E402
from writer import Writer  # noqa: E402


def bake(source_path, dest_path, body_name):
    source = Glb(source_path)
    if source.doc['nodes'][0]['name'] != f'bite_avatar_{body_name}':
        raise ValueError(f'{source_path}: unexpected base body for {body_name} wardrobe')
    writer = Writer(Body(body_name), '')
    writer.doc = deepcopy(source.doc)
    fit = Fit(writer.body)
    for (name, materials), model in zip(NEW_ITEMS.items(), (puffer, beanie, apron), strict=True):
        for material, color in materials.items():
            writer.material(material, color)
        groups = dict(model(fit).groups())
        writer.mesh(name, [(material, groups[material]) for material in materials])
    writer.doc['asset'].setdefault('extras', {})['biteWardrobeFinish'] = WARDROBE_REVISION
    Path(dest_path).write_bytes(repack(source, writer))


if __name__ == '__main__':
    bake(*sys.argv[sys.argv.index('--') + 1:])
