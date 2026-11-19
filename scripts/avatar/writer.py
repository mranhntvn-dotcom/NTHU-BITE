"""Deterministic embedded glTF 2 (GLB) writer for the avatar: skin, morph targets, textures, clips."""
import io
import json
import struct

from geom import normals
from rig import BONES, JOINT_NAMES

MORPHS = ['width', 'head', 'proportions']


def rgba(hex_color):
    return [round(int(hex_color[i:i + 2], 16) / 255, 4) for i in (1, 3, 5)] + [1]


class Writer:
    def __init__(self, body, node_name):
        self.body = body
        self.binary = bytearray()
        self.doc = {'asset': {'version': '2.0', 'generator': 'NTHU BITE Python avatar v3 (team boy/girl base meshes)'},
                    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': node_name, 'children': []}],
                    'bufferViews': [], 'accessors': [], 'meshes': [], 'materials': [], 'skins': [], 'animations': [],
                    'images': [], 'textures': [],
                    'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071},
                                 {'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 33071},
                                 {'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]}

    def view(self, data, target=None, stride=None):
        self.binary.extend(b'\0' * (-len(self.binary) % 4))
        entry = {'buffer': 0, 'byteOffset': len(self.binary), 'byteLength': len(data)}
        if target:
            entry['target'] = target
        if stride:
            entry['byteStride'] = stride
        self.doc['bufferViews'].append(entry)
        self.binary.extend(data)
        return len(self.doc['bufferViews']) - 1

    def accessor(self, rows, kind, component=5126, target=None, bounds=False, normalized=False):
        width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[kind]
        values = [v for row in rows for v in (row if isinstance(row, (list, tuple)) else [row])]
        data = struct.pack('<' + {5126: 'f', 5121: 'B', 5123: 'H', 5125: 'I'}[component] * len(values), *values)
        entry = {'bufferView': self.view(data, target), 'componentType': component, 'count': len(rows), 'type': kind}
        if normalized:
            entry['normalized'] = True
        if bounds:
            entry['min'] = [min(values[i::width]) for i in range(width)]
            entry['max'] = [max(values[i::width]) for i in range(width)]
        self.doc['accessors'].append(entry)
        return len(self.doc['accessors']) - 1

    def morph(self, shift):
        """Morph target VEC3: all-zero -> no data; mostly zero -> sparse; otherwise dense."""
        hot = [i for i, d in enumerate(shift) if any(abs(v) > 1e-7 for v in d)]
        if not hot:
            return self.zeros(len(shift))
        if len(hot) > .6 * len(shift):
            return self.accessor(shift, 'VEC3', bounds=True)
        flat = [v for i in hot for v in shift[i]]
        big = len(shift) > 65535
        idx = self.view(struct.pack('<' + ('I' if big else 'H') * len(hot), *hot))
        val = self.view(struct.pack('<' + 'f' * len(flat), *flat))
        lo = [min(0., min(flat[k::3])) for k in range(3)]
        hi = [max(0., max(flat[k::3])) for k in range(3)]
        self.doc['accessors'].append({'componentType': 5126, 'count': len(shift), 'type': 'VEC3', 'min': lo, 'max': hi,
                                      'sparse': {'count': len(hot), 'indices': {'bufferView': idx, 'componentType': 5125 if big else 5123},
                                                 'values': {'bufferView': val}}})
        return len(self.doc['accessors']) - 1

    def normals_i8(self, rows):
        """NORMAL as normalized signed bytes, padded to a 4-byte stride (KHR_mesh_quantization)."""
        packed = []
        for n in rows:
            packed += [max(-127, min(127, round(v * 127))) for v in n] + [0]
        data = struct.pack('<' + 'b' * len(packed), *packed)
        self.doc.setdefault('extensionsUsed', [])
        self.doc.setdefault('extensionsRequired', [])
        for key in ('extensionsUsed', 'extensionsRequired'):
            if 'KHR_mesh_quantization' not in self.doc[key]:
                self.doc[key].append('KHR_mesh_quantization')
        self.doc['accessors'].append({'bufferView': self.view(data, 34962, 4), 'componentType': 5120, 'normalized': True,
                                      'count': len(rows), 'type': 'VEC3'})
        return len(self.doc['accessors']) - 1

    def zeros(self, count):
        """VEC3 accessor without a buffer view: glTF defines its contents as all zeros (unused morph)."""
        self.doc['accessors'].append({'componentType': 5126, 'count': count, 'type': 'VEC3', 'min': [0, 0, 0], 'max': [0, 0, 0]})
        return len(self.doc['accessors']) - 1

    def texture(self, name, image, repeat_u=False, repeat=False):
        stream = io.BytesIO()
        image.save(stream, format='PNG', optimize=True)
        self.doc['images'].append({'name': name, 'mimeType': 'image/png', 'bufferView': self.view(stream.getvalue())})
        self.doc['textures'].append({'source': len(self.doc['images']) - 1, 'sampler': 2 if repeat else 1 if repeat_u else 0})
        return len(self.doc['textures']) - 1

    def material(self, name, color, texture=None, mask=False, double_sided=False):
        pbr = {'baseColorFactor': rgba(color) if isinstance(color, str) else color, 'metallicFactor': 0, 'roughnessFactor': .9}
        if texture is not None:
            pbr['baseColorTexture'] = {'index': texture}
        entry = {'name': name, 'pbrMetallicRoughness': pbr}
        if mask:
            entry.update({'alphaMode': 'MASK', 'alphaCutoff': .5})
        if double_sided:
            entry['doubleSided'] = True
        self.doc['materials'].append(entry)

    def skeleton(self):
        pos = self.body.pos
        self.nodes = {name: i + 1 for i, name in enumerate(JOINT_NAMES)}
        for name, parent, p in self.body.joints:
            origin = pos[parent] if parent else (0., 0., 0.)
            self.doc['nodes'].append({'name': name, 'translation': [round(p[i] - origin[i], 6) for i in range(3)]})
        for name, parent, _ in self.body.joints:
            self.doc['nodes'][self.nodes[parent] if parent else 0].setdefault('children', []).append(self.nodes[name])
        matrices = [[1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -x, -y, -z, 1] for _, _, (x, y, z) in self.body.joints]
        self.doc['skins'] = [{'name': 'Avatar skeleton', 'joints': [self.nodes[n] for n in JOINT_NAMES],
                              'skeleton': self.nodes['root'], 'inverseBindMatrices': self.accessor(matrices, 'MAT4')}]

    def attach(self, name, joint, position):
        """Empty node parented to a joint (accessory attachment point)."""
        origin = self.body.pos[joint]
        self.doc['nodes'][self.nodes[joint]].setdefault('children', []).append(len(self.doc['nodes']))
        self.doc['nodes'].append({'name': name, 'translation': [round(position[i] - origin[i], 6) for i in range(3)]})

    def delta(self, p, morph, w):
        b = self.body
        h = w.get(BONES['head'], 0.) + w.get(BONES['neck'], 0.) * .5
        if morph == 'width':
            return (p[0] * .14 * (1 - h), 0., (p[2] - b.pos['hips'][2]) * .10 * (1 - h))
        if morph == 'head':
            return tuple((p[i] - b.head_c[i]) * .12 * h for i in range(3))
        return (0., p[1] * .10 if p[1] < b.crotch else b.crotch * .10, 0.)

    def mesh(self, name, groups, visible=False):
        """groups: [(material, surface)] with surface = (points, tris, uv, weights)."""
        ids = {m['name']: i for i, m in enumerate(self.doc['materials'])}
        primitives = []
        for material, (neutral, tris, uv, weights), *_ in groups:
            if not tris:
                continue
            deltas = [[self.delta(p, m, w) for p, w in zip(neutral, weights)] for m in MORPHS]
            positions = [tuple(p[i] - .5 * sum(d[v][i] for d in deltas) for i in range(3)) for v, p in enumerate(neutral)]
            normal = normals(positions, tris)
            sj, sw = [], []
            for w in weights:
                top = sorted(w.items(), key=lambda it: (-it[1], it[0]))[:4]
                total = sum(v for _, v in top) or 1.
                top += [(0, 0.)] * (4 - len(top))
                q = [round(255 * v / total) for _, v in top]
                q[0] += 255 - sum(q)  # normalized bytes must sum to exactly 255
                sj.append(tuple(j for j, _ in top)); sw.append(tuple(q))
            big = len(positions) > 65535
            attributes = {'POSITION': self.accessor(positions, 'VEC3', target=34962, bounds=True),
                          'NORMAL': self.normals_i8(normal),
                          'TEXCOORD_0': self.accessor(uv, 'VEC2', target=34962),
                          'JOINTS_0': self.accessor(sj, 'VEC4', 5121, 34962),
                          'WEIGHTS_0': self.accessor(sw, 'VEC4', 5121, 34962, normalized=True)}
            targets = [{'POSITION': self.morph(shift)} for shift in deltas]
            primitives.append({'attributes': attributes, 'indices': self.accessor(tris, 'SCALAR', 5125 if big else 5123, 34963),
                               'material': ids[material], 'mode': 4, 'targets': targets})
        self.doc['meshes'].append({'name': name, 'primitives': primitives, 'weights': [.5] * len(MORPHS),
                                   'extras': {'targetNames': MORPHS}})
        self.doc['nodes'][0]['children'].append(len(self.doc['nodes']))
        self.doc['nodes'].append({'name': name, 'mesh': len(self.doc['meshes']) - 1, 'skin': 0, 'extras': {'visible': visible}})
        return sum(len(g[1][1]) // 3 for g in groups)

    def animations(self, clips):
        for name, times, rotations, translations in clips:
            anim = {'name': name, 'samplers': [], 'channels': []}
            inp = self.accessor(times, 'SCALAR', bounds=True)
            for path, table, kind in (('rotation', rotations, 'VEC4'), ('translation', translations, 'VEC3')):
                for joint in sorted(table):
                    values = [[round(v, 6) for v in row] for row in table[joint]]
                    anim['channels'].append({'sampler': len(anim['samplers']), 'target': {'node': self.nodes[joint], 'path': path}})
                    anim['samplers'].append({'input': inp, 'interpolation': 'LINEAR', 'output': self.accessor(values, kind)})
            self.doc['animations'].append(anim)

    def finish(self):
        self.doc['buffers'] = [{'byteLength': len(self.binary)}]
        data = json.dumps(self.doc, separators=(',', ':'), allow_nan=False).encode()
        data += b' ' * (-len(data) % 4)
        binary = bytes(self.binary) + b'\0' * (-len(self.binary) % 4)
        return (struct.pack('<4sII', b'glTF', 2, 28 + len(data) + len(binary)) + struct.pack('<I4s', len(data), b'JSON') + data
                + struct.pack('<I4s', len(binary), b'BIN\0') + binary)
