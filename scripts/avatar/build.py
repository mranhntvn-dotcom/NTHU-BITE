"""Build the avatar GLBs (one per base body, same mesh/material/joint/clip names).

    .venv/bin/python scripts/avatar/build.py --out apps/client/assets/avatar

Writes bite-avatar-boy.glb, bite-avatar-girl.glb and bite-avatar-v3.json (the manifest).
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from poses import clips  # noqa: E402
from rig import JOINT_NAMES, Body  # noqa: E402
from writer import MORPHS, Writer  # noqa: E402
import wardrobe  # noqa: E402

BODIES = ('boy', 'girl')
MAX_BYTES, MAX_TRIANGLES = 40_000_000, 900_000
COLORS = {'Skin': '#FFE0CC', 'Underwear': '#FAFAFA'}


def build(name):
    body = Body(name)
    writer = Writer(body, 'bite_avatar_' + name)
    for material, color in COLORS.items():
        writer.material(material, color)
    wardrobe.materials(writer)
    writer.skeleton()
    wardrobe.attachments(writer, body)
    triangles = 0
    meshes = wardrobe.meshes(body)
    for mesh_name, groups in meshes:
        triangles += writer.mesh(mesh_name, groups, visible=mesh_name in ('Body', 'Under_top', 'Under_shorts'))
    writer.animations(clips(body))
    raw = writer.finish()
    if len(raw) > MAX_BYTES or triangles > MAX_TRIANGLES:
        raise ValueError(f'{name} exceeds the asset budget: {len(raw)} bytes, {triangles} triangles')
    return raw, writer.doc, triangles, body


def main():
    from finish import finish_asset

    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='apps/client/assets/avatar')
    ap.add_argument('--body', choices=BODIES)
    ap.add_argument('--source', action='store_true', help='Write the original geometry before Blender')
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {'model_id': 'bite_avatar_v3', 'version': 3, 'units': 'meters', 'up': '+Y', 'forward': '+Z',
                'height_m': 1.25, 'joint_names': JOINT_NAMES, 'morph_names': MORPHS, 'bodies': {}}
    with TemporaryDirectory(prefix='.avatar-build-', dir=out.resolve()) as temp:
        stage = Path(temp)
        for name in ([args.body] if args.body else BODIES):
            raw, doc, triangles, _ = build(name)
            file = f'bite-avatar-{name}.glb'
            dest = stage / file
            if args.source:
                dest.write_bytes(raw)
            else:
                with TemporaryDirectory(dir=stage) as temp:
                    source = Path(temp) / 'source.glb'
                    source.write_bytes(raw)
                    finished, _, baked = finish_asset(source, Path(temp), name)
                    finished.replace(dest)
                    raw, doc, triangles = baked.raw, baked.doc, baked.triangles
            manifest['bodies'][name] = {'file': file, 'bytes': len(raw),
                                        'sha256': hashlib.sha256(raw).hexdigest(), 'triangles': triangles}
            manifest['mesh_names'] = [m['name'] for m in doc['meshes']]
            manifest['material_names'] = [m['name'] for m in doc['materials']]
            manifest['animations'] = [a['name'] for a in doc['animations']]
            manifest['attachment_names'] = [n['name'] for n in doc['nodes'] if n['name'].startswith('Attach_')]
            print(f'{file}: {len(raw) / 1e6:.2f} MB, {triangles} triangles, {len(doc["meshes"])} meshes')
        (stage / 'bite-avatar-v3.json').write_text(json.dumps(manifest, indent=2) + '\n')
        for file in stage.iterdir():
            file.replace(out / file.name)


if __name__ == '__main__':
    main()
