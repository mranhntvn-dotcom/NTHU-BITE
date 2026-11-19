"""Developer-only: import the team's boy/girl base meshes (Tripo exports) into small JSON files.

    python scripts/avatar/import_base.py Refs/boy_model_3d.glb Refs/girl_model_3d.glb

Each mesh is centred on x, put on the floor (y = 0) and scaled to the 1.25 m avatar contract
(+Y up, +Z forward, +X = figure's left), then written to `scripts/avatar/data/base_<body>.json`
(positions + triangle indices). Pure Python; the generator reads only these JSON files.
"""
import json
import struct
import sys
from pathlib import Path

HEIGHT_M = 1.25
DATA = Path(__file__).resolve().parent / 'data'


def read_glb(path):
    data = Path(path).read_bytes()
    n = struct.unpack('<I', data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    blob = data[20 + n + 8:]

    def accessor(i):
        a = doc['accessors'][i]
        view = doc['bufferViews'][a['bufferView']]
        width = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        code = {5126: 'f', 5125: 'I', 5123: 'H'}[a['componentType']]
        raw = struct.unpack_from('<' + code * (a['count'] * width), blob, view.get('byteOffset', 0) + a.get('byteOffset', 0))
        return [raw[k:k + width] for k in range(0, len(raw), width)] if width > 1 else list(raw)
    prim = doc['meshes'][0]['primitives'][0]
    return accessor(prim['attributes']['POSITION']), accessor(prim['indices'])


def main():
    for path in sys.argv[1:]:
        body = 'girl' if 'girl' in Path(path).name.lower() else 'boy'
        points, indices = read_glb(path)
        low, high = min(p[1] for p in points), max(p[1] for p in points)
        k = HEIGHT_M / (high - low)
        cx = (max(p[0] for p in points) + min(p[0] for p in points)) / 2
        scaled = [[round((x - cx) * k, 5), round((y - low) * k, 5), round(z * k, 5)] for x, y, z in points]
        DATA.mkdir(parents=True, exist_ok=True)
        out = DATA / f'base_{body}.json'
        out.write_text(json.dumps({'source': f'Team-supplied {body} base mesh (Tripo export), scaled to 1.25 m',
                                   'positions': scaled, 'indices': list(indices)}, separators=(',', ':')))
        print(f'{out}: {len(scaled)} vertices, {len(indices) // 3} triangles')


if __name__ == '__main__':
    main()
