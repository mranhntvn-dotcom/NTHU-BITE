"""Validate a bundled avatar GLB before shipping.

Checks the container only: a glTF 2.0 binary with one JSON chunk and one embedded
buffer, no required decoder extensions and no external or data URIs (the local MVP
must render without contacting an asset host), within the avatar asset budget.
Avatar content (meshes, garments, hair) is checked by `scripts/avatar/build.py`
and `backend/tests/test_avatar_v3.py`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

MAX_BYTES = 10_000_000  # same budget as scripts/avatar/build.py
ASSET_DIR = Path(__file__).resolve().parents[1] / 'apps/client/assets/avatar'
BODIES = ('bite-avatar-boy.glb', 'bite-avatar-girl.glb')


def inspect_glb(raw: bytes) -> dict:
    if len(raw) > MAX_BYTES or len(raw) < 20:
        raise ValueError(f'GLB must be between 20 bytes and {MAX_BYTES} bytes')
    magic, version, declared = struct.unpack_from('<4sII', raw)
    if magic != b'glTF' or version != 2 or declared != len(raw):
        raise ValueError('Invalid GLB v2 header or length')
    cursor, chunks = 12, []
    while cursor < len(raw):
        if cursor + 8 > len(raw):
            raise ValueError('Truncated GLB chunk header')
        size, kind = struct.unpack_from('<I4s', raw, cursor)
        cursor += 8
        if size % 4 or size == 0 or cursor + size > len(raw):
            raise ValueError('Invalid GLB chunk length')
        chunks.append((kind, raw[cursor:cursor + size]))
        cursor += size
    if [c[0] for c in chunks] != [b'JSON', b'BIN\x00']:
        raise ValueError('Expected one JSON chunk followed by one embedded buffer')
    document = json.loads(chunks[0][1].decode('utf-8'))
    if document.get('asset', {}).get('version') != '2.0':
        raise ValueError('Expected glTF 2.0')
    if document.get('extensionsRequired'):
        raise ValueError('Asset must not require decoder extensions')
    for collection in ('buffers', 'images'):
        for entry in document.get(collection, []):
            if entry.get('uri'):
                raise ValueError('External or data URIs are not permitted in bundled assets')
    buffers = document.get('buffers', [])
    if len(buffers) != 1 or not 0 <= len(chunks[1][1]) - buffers[0]['byteLength'] <= 3:
        raise ValueError('Embedded buffer size mismatch')
    for view in document.get('bufferViews', []):
        offset = view.get('byteOffset', 0)
        if view.get('buffer') != 0 or offset < 0 or view['byteLength'] < 0 \
                or offset + view['byteLength'] > buffers[0]['byteLength']:
            raise ValueError('Invalid buffer view')
    if not document.get('meshes'):
        raise ValueError('Asset has no geometry')
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'meshes': len(document['meshes']),
            'animations': sorted(a.get('name', '') for a in document.get('animations', [])),
            'external_uris': 0}


def verify(asset: Path) -> dict:
    return inspect_glb(asset.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets', nargs='*', type=Path, default=[ASSET_DIR / b for b in BODIES])
    args = parser.parse_args()
    print(json.dumps({str(a.name): verify(a) for a in args.assets}, indent=2))


if __name__ == '__main__':
    main()
