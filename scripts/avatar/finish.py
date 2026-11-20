"""Apply the Blender finishing passes to the avatar GLBs."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from blender.compare_wardrobe import compare_wardrobe
from blender.hair_settings import HAIR_REVISION
from blender.settings import FINISH_REVISION
from blender.wardrobe_settings import WARDROBE_REVISION
from build import BODIES
from compare_glb import Glb, compare

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BLENDER = shutil.which('blender') or '/snap/bin/blender'


def bake(source, dest, script, blender, *args, check=compare):
    subprocess.run([blender, '-b', '--factory-startup', '--python-exit-code', '1',
                    '-P', str(HERE / 'blender' / script), '--', str(source), str(dest), *args],
                   check=True)
    after = Glb(dest)
    check(Glb(source), after)
    return after


def finish_asset(source, stage, body, blender=BLENDER):
    before = Glb(source)
    extras = before.doc['asset'].get('extras', {})
    garment_rev, hair_rev = extras.get('biteGarmentFinish'), extras.get('biteHairFinish')
    wardrobe_rev = extras.get('biteWardrobeFinish')
    if ('biteFitFinish' in extras or garment_rev not in (None, FINISH_REVISION)
            or hair_rev not in (None, 1, HAIR_REVISION)
            or wardrobe_rev not in (None, WARDROBE_REVISION)):
        raise ValueError(f'{source.name}: unsupported finish revision. Run build.py to rebuild.')
    dest, after = source, before
    if garment_rev is None:
        dest = stage / f'garment-{body}.glb'
        after = bake(source, dest, 'finish_meshes.py', blender)
    if hair_rev != HAIR_REVISION:
        previous, dest = dest, stage / f'hair-{body}.glb'
        after = bake(previous, dest, 'finish_hair.py', blender, body)
    if wardrobe_rev is None:
        previous, dest = dest, stage / f'wardrobe-{body}.glb'
        after = bake(previous, dest, 'finish_wardrobe.py', blender, body, check=compare_wardrobe)
    if dest == source:
        compare(before, after)
    return dest, before, after


def manifest_text(path, assets):
    if not path.is_file():
        return
    manifest = json.loads(path.read_text())
    for name, asset in assets.items():
        manifest['bodies'][name] = {'file': f'bite-avatar-{name}.glb', 'bytes': len(asset.raw),
                                    'sha256': hashlib.sha256(asset.raw).hexdigest(),
                                    'triangles': asset.triangles}
    manifest['mesh_names'] = [mesh['name'] for mesh in asset.doc['meshes']]
    manifest['material_names'] = [material['name'] for material in asset.doc['materials']]
    return json.dumps(manifest, indent=2) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, default=ROOT / 'apps/client/assets/avatar')
    parser.add_argument('--blender', default=BLENDER)
    args = parser.parse_args()
    files = [args.assets.resolve() / f'bite-avatar-{body}.glb' for body in BODIES]
    with TemporaryDirectory(prefix='.blender-finish-', dir=files[0].parent) as temp:
        staged, assets = [], {}
        for body, source in zip(BODIES, files, strict=True):
            try:
                dest, before, after = finish_asset(source, Path(temp), body, args.blender)
            except ValueError as error:
                parser.exit(1, f'{error}\n')
            assets[body] = after
            if dest == source:
                print(f'{source.name}: already finished')
                continue
            print(f'{source.name}: {before.triangles:,} -> {after.triangles:,} triangles, '
                  f'{len(before.raw):,} -> {len(after.raw):,} bytes')
            staged.append((source, dest))
        manifest = files[0].parent / 'bite-avatar-v3.json'
        data = manifest_text(manifest, assets)
        if data is not None and data != manifest.read_text():
            dest = Path(temp) / manifest.name
            dest.write_text(data)
            staged.append((manifest, dest))
        for source, dest in staged:
            dest.chmod(source.stat().st_mode & 0o777)
            dest.replace(source)


if __name__ == '__main__':
    main()
