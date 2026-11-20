"""Render the five pilot garments on each body in Idle and Wave, before and after."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True

PANEL = {
    'Top_hoodie': ('Bottom_straight', 'Shoes_hightops', .77, .71,
                   {'Top': '#EEE1CE', 'TopAccent': '#BFA7CF'}),
    'Outer_varsity': ('Top_tee', 'Bottom_straight', 'Shoes_hightops', .76, .73,
                      {'Outer': '#7860AF', 'OuterRib': '#4D347E'}),
    'Bottom_pleated': ('Top_shirt', 'Shoes_loafers', .50, .49,
                       {'Bottom': '#B886A0', 'Top': '#F6F1E7'}),
    'Shoes_sneakers': ('Top_tee', 'Bottom_shorts', .105, .32,
                       {'Shoes': '#9E5C76', 'ShoesAccent': '#EFE7E6'}),
    'Bottom_cargo': ('Top_tee', 'Shoes_loafers', .33, .74,
                     {'Bottom': '#8B9573', 'BottomAccent': '#657653'}),
}


def rgb(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in channels)


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def stage():
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = scene.render.resolution_y = 384
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'AgX'

    # Blender is Z-up, so the Studio's (x, y, z) lights become (x, -z, y).
    def sun(name, position, energy, color):
        light = bpy.data.lights.new(name, 'SUN')
        light.energy, light.color, light.angle = energy, rgb(color), .28
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = position
        aim(obj, (0, 0, .65))

    sun('Key', (2.5, -3, 4), 2.05, '#FFFDF6')
    sun('Rim', (-2.5, 3, 2), 1.05, '#FFE2B8')
    sun('Fill', (-2, -4, 1.4), .75, '#DEDFF0')
    camera = bpy.data.cameras.new('Three-quarter')
    camera.type = 'ORTHO'
    scene.camera = bpy.data.objects.new(camera.name, camera)
    scene.collection.objects.link(scene.camera)
    return scene


def pose(scene, rig, clip):
    animation = rig.animation_data
    animation.use_nla = False
    action = bpy.data.actions[clip]
    animation.action = action
    animation.action_slot = action.slots[0]
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    # Match the Studio's static inspection time for these clips.
    frame = 0 if clip == 'Idle' else action.frame_range[1] * .3
    scene.frame_set(int(frame), subframe=frame % 1)


def render_asset(source, dest, body, variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source), bone_heuristic='BLENDER', loglevel=2)
    scene = stage()
    rig = next(obj for obj in scene.objects if obj.type == 'ARMATURE')
    meshes = {obj.name: obj for obj in scene.objects if obj.type == 'MESH'}
    head = {'Body', 'Hair_short', 'Face_bright'} if body == 'boy' else {'Body', 'Hair_bob', 'Face_sweet'}
    for item, (*under, center, scale, tint) in PANEL.items():
        shown = head | set(under) | {item}
        for name, obj in meshes.items():
            obj.hide_render = name not in shown
        scene.camera.location = (2.3, -4.4, center + .35)
        aim(scene.camera, (0, 0, center))
        scene.camera.data.ortho_scale = scale
        sockets = {name: next(node.inputs['Base Color'] for node in bpy.data.materials[name].node_tree.nodes
                              if node.type == 'BSDF_PRINCIPLED') for name in tint}
        previous = {name: tuple(socket.default_value) for name, socket in sockets.items()}
        for name, value in tint.items():
            sockets[name].default_value = (*rgb(value), 1)
        for clip in ('Idle', 'Wave'):
            pose(scene, rig, clip)
            scene.render.filepath = str(dest / f'{item}-{body}-{clip}-{variant}.png')
            bpy.ops.render.render(write_still=True)
        for name, value in previous.items():
            sockets[name].default_value = value


def main():
    before, after, out = (Path(arg).resolve() for arg in sys.argv[sys.argv.index('--') + 1:])
    out.mkdir(parents=True, exist_ok=True)
    for variant, assets in (('before', before), ('after', after)):
        for body in ('boy', 'girl'):
            render_asset(assets / f'bite-avatar-{body}.glb', out, body, variant)


if __name__ == '__main__':
    main()
