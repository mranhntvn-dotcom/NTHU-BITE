"""Render the relaxed wardrobe review frames and item-only catalog icons."""
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from render_compare import aim, pose, rgb, stage  # noqa: E402

OUTFITS = {
    'tee': ('Top_tee Bottom_wide Shoes_sneakers', .485, 1.04,
            {'Top': '#EEDDBE', 'TopAccent': '#D4BD98', 'Bottom': '#465D7F'}),
    'shirt': ('Top_shirt Neck_tie Outer_blazer Bottom_straight Shoes_loafers', .485, 1.04,
              {'Top': '#EDE9E0', 'Outer': '#686C87', 'OuterTrim': '#D3B4A3', 'Bottom': '#595867', 'Tie': '#A33954'}),
    'hoodie': ('Top_hoodie Bottom_cargo Shoes_sneakers', .485, 1.04,
               {'Top': '#BCA4DC', 'TopAccent': '#987EBA', 'Bottom': '#83846A', 'BottomAccent': '#6D6B54'}),
    'stripe': ('Top_stripe Bottom_straight Shoes_loafers', .485, 1.04,
               {'TopStripe': '#B2574F', 'Bottom': '#50586C'}),
    'cardigan': ('Top_cardigan Bottom_ruffle Shoes_loafers', .485, 1.04,
                 {'TopKnit': '#A783B9', 'Bottom': '#567C79'}),
    'varsity': ('Outer_varsity Top_tee Bottom_shorts Shoes_hightops', .485, 1.04,
                {'Outer': '#7656A0', 'OuterRib': '#533978', 'Bottom': '#756454'}),
    'nthu_puffer': ('Outer_nthu_puffer Top_tee Bottom_straight Shoes_sneakers', .82, .92,
                    {'PufferShell': '#6B2C91', 'PufferRib': '#44265F', 'Bottom': '#697489'}),
    'bubble_tea_beanie': ('Acc_bubble_tea_beanie Top_stripe Bottom_wide Shoes_sneakers', 1.04, .83,
                         {'TopStripe': '#47786B', 'Bottom': '#546783'}),
    'chef_apron': ('Outer_chef_apron Top_tee Bottom_wide Shoes_sneakers', .74, .97,
                   {'Top': '#ECE3D3', 'ApronCanvas': '#AC4137', 'ApronBinding': '#692D2D', 'Bottom': '#637F83'}),
}
NEW = {'nthu_puffer': 'Outer_nthu_puffer', 'bubble_tea_beanie': 'Acc_bubble_tea_beanie',
       'chef_apron': 'Outer_chef_apron'}


def world_bounds(obj):
    return [obj.matrix_world @ Vector(point) for point in obj.bound_box]


def render(source, output, body, variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic='BLENDER', loglevel=2)
    scene = stage()
    scene.eevee.taa_render_samples = 12
    scene.render.resolution_x = scene.render.resolution_y = 320
    rig = next(obj for obj in scene.objects if obj.type == 'ARMATURE')
    meshes = {obj.name: obj for obj in scene.objects if obj.type == 'MESH'}
    head = {'Body', 'Hair_short', 'Face_bright'} if body == 'boy' else {'Body', 'Hair_bob', 'Face_sweet'}

    def show(visible):
        for name, obj in meshes.items():
            obj.hide_render = name not in visible

    def frame(y, scale, angle):
        scene.camera.location = (angle * 4.4, -4.4, y + .30)
        aim(scene.camera, (0, 0, y))
        scene.camera.data.ortho_scale = scale

    def save(name):
        scene.render.filepath = str(output / (name + '.png'))
        bpy.ops.render.render(write_still=True)

    for key, (layers, center, scale, tints) in OUTFITS.items():
        if key in NEW and variant == 'before':
            continue
        if key == 'cardigan' and body == 'boy':
            layers = layers.replace('Bottom_ruffle', 'Bottom_shorts')
        show(head | set(layers.split()))
        sockets = {name: next(n.inputs['Base Color'] for n in bpy.data.materials[name].node_tree.nodes
                              if n.type == 'BSDF_PRINCIPLED') for name in tints}
        previous = {name: tuple(socket.default_value) for name, socket in sockets.items()}
        for name, value in tints.items():
            sockets[name].default_value = (*rgb(value), 1)
        frame(center, scale, .23 if key in NEW else .74)
        for clip in ('Idle', 'Wave'):
            pose(scene, rig, clip)
            save(f'{key}-{body}-{clip}-{variant}')
        for name, value in previous.items():
            sockets[name].default_value = value

    if variant == 'after' and body == 'boy':
        # Match the item renderer's front camera and bounds-based framing.
        rig.animation_data.action = None
        for bone in rig.pose.bones:
            bone.matrix_basis.identity()
        bpy.context.view_layer.update()
        scene.render.resolution_x = scene.render.resolution_y = 384
        scene.eevee.taa_render_samples = 32
        scene.camera.data.type = 'PERSP'
        scene.camera.data.angle = radians(22)
        for key, name in NEW.items():
            group = {n for n in meshes if n == name or n.startswith(name + '_')}
            show(group)
            corners = [p for n in group for p in world_bounds(meshes[n])]
            dims = [(min(p[i] for p in corners), max(p[i] for p in corners)) for i in range(3)]
            span = max(.30, dims[0][1] - dims[0][0], dims[2][1] - dims[2][0]) * 1.30
            zoom, y = min(4, 1.25 / span), sum(dims[2]) / 2 + .035
            scene.camera.location = (0, -3.6 / zoom, y)
            aim(scene.camera, (0, 0, y - .04))
            save('item_' + key)


def main():
    before, after, out = (Path(arg).resolve() for arg in sys.argv[sys.argv.index('--') + 1:][:3])
    jobs = sys.argv[sys.argv.index('--') + 4:]
    out.mkdir(parents=True, exist_ok=True)
    for variant, assets in (('before', before), ('after', after)):
        for body in ('boy', 'girl'):
            if not jobs or f'{variant}-{body}' in jobs:
                render(assets / f'bite-avatar-{body}.glb', out, body, variant)


if __name__ == '__main__':
    main()
