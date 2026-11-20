"""Bake Blender modifiers on pilot primitives and write them into the original GLB."""
import sys
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blender.glb import Glb, repack  # noqa: E402
from blender.settings import FINISH_REVISION, PILOTS  # noqa: E402
from writer import Writer  # noqa: E402


def apply(obj, kind, **settings):
    modifier = obj.modifiers.new(kind, kind)
    for name, value in settings.items():
        setattr(modifier, name, value)
    if bpy.ops.object.modifier_apply(modifier=modifier.name) != {'FINISHED'}:
        raise RuntimeError(f'{obj.name}: failed to apply {kind}')


def weld_seams(points, triangles, joints, weights):
    """Join opposite coincident boundary edges while retaining separate UV corners."""
    edge_count = Counter(edge for a, b, c in triangles for edge in ((a, b), (b, c), (c, a)))
    by_position = defaultdict(list)
    for a, b in edge_count:
        if (b, a) not in edge_count:
            key = tuple((points[i], joints[i], weights[i]) for i in (a, b))
            by_position[key].append((a, b))
    vertex_map = list(range(len(points)))

    def root(index):
        while vertex_map[index] != index:
            index = vertex_map[index]
        return index

    for key, edges in by_position.items():
        other = by_position.get(key[::-1], ())
        if len(edges) == len(other) == 1 and key < key[::-1]:
            a, b = edges[0]
            d, c = other[0]
            for first, second in ((a, c), (b, d)):
                x, y = root(first), root(second)
                vertex_map[max(x, y)] = min(x, y)
    return [root(i) for i in range(len(points))]


def mark_lips(mesh, hem_only):
    """Select the outside/rim junction while leaving internal seams alone."""
    sides = {}
    for face in mesh.polygons:
        for key in face.edge_keys:
            sides.setdefault(key, set()).add(face.material_index)
    weights = mesh.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
    hem_y = min(vertex.co.y for vertex in mesh.vertices) + .012
    for edge in mesh.edges:
        if sides[edge.key] == {0, 2} and (
            not hem_only or all(mesh.vertices[i].co.y <= hem_y for i in edge.vertices)
        ):
            weights.data[edge.index].value = 1


def bake_primitive(source, writer, primitive, thickness, bevel, hem_only, slots):
    attrs = primitive['attributes']
    points = source.rows(attrs['POSITION'])
    uv = source.rows(attrs['TEXCOORD_0'])
    indices = [i for (i,) in source.rows(primitive['indices'])]
    faces = list(zip(indices[::3], indices[1::3], indices[2::3], strict=True))
    joints = source.rows(attrs['JOINTS_0'])
    weights = source.rows(attrs['WEIGHTS_0'])
    weld = weld_seams(points, faces, joints, weights)
    used = sorted(set(weld))
    compact = {old: new for new, old in enumerate(used)}
    mesh = bpy.data.meshes.new('Cloth')
    mesh.from_pydata([points[i] for i in used], [],
                     [tuple(compact[weld[i]] for i in face) for face in faces], shade_flat=False)
    for material in slots:
        mesh.materials.append(material)
    targets = [target['POSITION'] for target in primitive['targets']]
    for i in targets:
        delta = mesh.attributes.new(f'morph_{i}', 'FLOAT_VECTOR', 'POINT')
        shifts = source.rows(i)
        delta.data.foreach_set('vector', [v for old in used for v in shifts[old]])
    # Keep source UV corners apart from Bevel's UV island averaging, which varies at float precision.
    uv_corners = mesh.attributes.new('source_uv', 'FLOAT_VECTOR', 'CORNER')
    uv_corners.data.foreach_set('vector', [value for i in indices for value in (*uv[i], 0.)])
    obj = bpy.data.objects.new('Cloth', mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    groups = [obj.vertex_groups.new(name=str(i)) for i in range(len(source.doc['skins'][0]['joints']))]
    for i, old in enumerate(used):
        for joint, weight in zip(joints[old], weights[old], strict=True):
            if weight:
                groups[joint].add([i], weight / 255, 'REPLACE')

    # Limit relaxation to a few millimetres so neighboring trims and the chest print still fit.
    if not bevel:
        apply(obj, 'SMOOTH', factor=.65, iterations=3)
        for vertex, old in zip(obj.data.vertices, used, strict=True):
            start = Vector(points[old])
            move = vertex.co - start
            if move.length > .003:
                vertex.co = start + move.normalized() * .003

    # Material indices tag the generated inner sheet and rims for selective export.
    apply(obj, 'SOLIDIFY', thickness=thickness, offset=-1, use_quality_normals=True,
          material_offset=1, material_offset_rim=2)
    if bevel:
        mark_lips(obj.data, hem_only)
        apply(obj, 'BEVEL', limit_method='WEIGHT', width=bevel, segments=2, material=2)
    apply(obj, 'WEIGHTED_NORMAL', mode='FACE_AREA_WITH_ANGLE', weight=25, keep_sharp=True)

    mesh = obj.data
    mesh.calc_loop_triangles()
    corner_normals = mesh.corner_normals
    corner_uv = mesh.attributes['source_uv'].data
    vertices, flat = {}, []
    positions, normals, texcoords, vertex_ids, new_joints, new_weights = [], [], [], [], [], []
    for tri in mesh.loop_triangles:
        if tri.material_index == 1:
            continue  # Keep the visible wall and rounded lip, omit the hidden inner sheet.
        for loop_index, vertex_index in zip(tri.loops, tri.vertices, strict=True):
            normal = tuple(round(n * 127) for n in corner_normals[loop_index].vector)
            texcoord = tuple(corner_uv[loop_index].vector[:2])
            key = (vertex_index, normal, texcoord)
            if key not in vertices:
                vertices[key] = len(positions)
                vertex = mesh.vertices[vertex_index]
                positions.append(tuple(vertex.co))
                normals.append(tuple(n / 127 for n in normal))
                texcoords.append(texcoord)
                vertex_ids.append(vertex_index)
                skin = sorted(((g.group, g.weight) for g in vertex.groups if g.weight > 0),
                              key=lambda item: (-item[1], item[0]))[:4]
                total = sum(w for _, w in skin)
                if total < .99:
                    raise ValueError(f'Modifier lost skin weights at vertex {vertex_index}: {skin}')
                skin.extend([(0, 0.)] * (4 - len(skin)))
                packed = [round(w * 255 / total) for _, w in skin]
                packed[0] += 255 - sum(packed)
                new_joints.append(tuple(j for j, _ in skin))
                new_weights.append(tuple(packed))
            flat.append(vertices[key])

    new = {
        attrs['POSITION']: writer.accessor(positions, 'VEC3', target=34962, bounds=True),
        attrs['NORMAL']: writer.normals_i8(normals),
        attrs['TEXCOORD_0']: writer.accessor(texcoords, 'VEC2', target=34962),
        attrs['JOINTS_0']: writer.accessor(new_joints, 'VEC4', 5121, 34962),
        attrs['WEIGHTS_0']: writer.accessor(new_weights, 'VEC4', 5121, 34962, normalized=True),
        primitive['indices']: writer.accessor(flat, 'SCALAR', 5125 if len(positions) > 65535 else 5123, 34963),
    }
    for index in targets:
        delta = mesh.attributes[f'morph_{index}'].data
        new[index] = writer.morph([tuple(delta[i].vector) for i in vertex_ids])

    print(f'  {len(points)} -> {len(positions)} vertices, {len(indices) // 3} -> {len(flat) // 3} triangles')
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    return new


def finish(source_path, dest_path):
    source = Glb(source_path)
    doc = source.doc
    writer = Writer(None, '')
    writer.doc = deepcopy(doc)
    # Old view IDs stay valid while writing the replacements to a separate buffer.
    slots = [bpy.data.materials.new(label) for label in ('Outside', 'Inside', 'Rim')]
    edits = {}
    for mesh in doc['meshes']:
        if mesh['name'] not in PILOTS:
            continue
        thickness, bevel, materials, trim = PILOTS[mesh['name']]
        for primitive in mesh['primitives']:
            material = doc['materials'][primitive['material']]['name']
            if material in materials:
                print(f'{mesh["name"]} / {material}')
                edits.update(bake_primitive(source, writer, primitive, thickness,
                                            bevel if material == trim else 0,
                                            mesh['name'] == 'Bottom_pleated', slots))
    accessors = writer.doc['accessors']
    for index, replacement in edits.items():
        accessors[index] = accessors[replacement]
    del accessors[len(doc['accessors']):]
    writer.doc['asset'].setdefault('extras', {})['biteGarmentFinish'] = FINISH_REVISION
    Path(dest_path).write_bytes(repack(source, writer))


if __name__ == '__main__':
    finish(*sys.argv[sys.argv.index('--') + 1:])
