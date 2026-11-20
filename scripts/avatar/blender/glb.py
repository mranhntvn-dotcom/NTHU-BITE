"""Read embedded avatar geometry and repack it with the original glTF writer."""
import json
import struct
from pathlib import Path


COMPONENTS = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
WIDTHS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class Glb:
    """Read the generator's embedded, single-buffer glTF 2.0 layout."""

    def __init__(self, path):
        self.raw = Path(path).read_bytes()
        magic, version, size, json_size, kind = struct.unpack_from('<4sIII4s', self.raw)
        if (magic, version, size, kind) != (b'glTF', 2, len(self.raw), b'JSON'):
            raise ValueError(f'{path}: invalid GLB header')
        end = 20 + json_size
        bin_size, kind = struct.unpack_from('<I4s', self.raw, end)
        if kind != b'BIN\0' or end + 8 + bin_size != size:
            raise ValueError(f'{path}: expected one embedded BIN chunk')
        self.doc = json.loads(self.raw[20:end])
        self.bin = memoryview(self.raw)[end + 8:]

    def view(self, index):
        view = self.doc['bufferViews'][index]
        start = view.get('byteOffset', 0)
        return self.bin[start:start + view['byteLength']]

    def payload(self, index):
        def freeze(ref):
            return {key: self.view(value) if key == 'bufferView' else value
                    for key, value in ref.items()}

        data = freeze(self.doc['accessors'][index])
        if 'sparse' in data:
            sparse = data['sparse']
            data['sparse'] = {**sparse, 'indices': freeze(sparse['indices']),
                              'values': freeze(sparse['values'])}
        return data

    def rows(self, index):
        """Return stored components, before glTF integer normalization."""
        accessor = self.doc['accessors'][index]
        count = accessor['count']
        width = WIDTHS[accessor['type']]
        component = accessor['componentType']
        if 'bufferView' in accessor:
            rows = self._rows(accessor, count, component, width)
        else:
            rows = [(0,) * width] * count
        if 'sparse' in accessor:
            sparse = accessor['sparse']
            hot = self._rows(sparse['indices'], sparse['count'], sparse['indices']['componentType'], 1)
            values = self._rows(sparse['values'], sparse['count'], component, width)
            for (i,), value in zip(hot, values, strict=True):
                rows[i] = value
        return rows

    def _rows(self, ref, count, component, width):
        reader = struct.Struct('<' + COMPONENTS[component] * width)
        view = self.view(ref['bufferView'])
        stride = self.doc['bufferViews'][ref['bufferView']].get('byteStride', reader.size)
        offset = ref.get('byteOffset', 0)
        if stride == reader.size:
            return list(reader.iter_unpack(view[offset:offset + count * stride]))
        return [reader.unpack_from(view, offset + i * stride) for i in range(count)]

    @property
    def triangles(self):
        return sum(self.doc['accessors'][p['indices']]['count'] // 3
                   for mesh in self.doc['meshes'] for p in mesh['primitives'])


def repack(source, writer):
    """Copy live buffer views in original order and release replaced geometry."""
    doc = writer.doc
    refs = doc['accessors'] + doc['images']
    for accessor in doc['accessors']:
        if 'sparse' in accessor:
            refs.extend([accessor['sparse']['indices'], accessor['sparse']['values']])
    ids = sorted({ref['bufferView'] for ref in refs if 'bufferView' in ref})
    views, data = doc['bufferViews'], writer.binary
    writer.binary, doc['bufferViews'] = bytearray(), []
    remap = {}
    for index in ids:
        view = views[index]
        start = view.get('byteOffset', 0)
        payload = (source.view(index) if index < len(source.doc['bufferViews'])
                   else data[start:start + view['byteLength']])
        remap[index] = writer.view(payload, view.get('target'), view.get('byteStride'))
    for ref in refs:
        if 'bufferView' in ref:
            ref['bufferView'] = remap[ref['bufferView']]
    return writer.finish()
