"""Whole-repository measurement boundaries and bundled-asset corruption checks."""
import json
import struct

import pytest

from source_metrics import measure
from check_character_asset import ASSET_DIR, BODIES, inspect_glb, verify


def test_metrics_include_all_first_party_languages_and_prune_dependencies(tmp_path):
    for name, text in {'main.py': 'print(1)\n\nprint(2)\n', 'ui.tsx': 'view\n',
                       'demo.html': '<p>demo</p>', 'README.md': '# prose',
                       'node_modules/padded.py': 'ignore\n' * 100,
                       '.agents/skills/fake.py': 'ignore\n',
                       'artifacts/export.js': 'generated\n', 'types.d.ts': 'generated'}.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    report = measure(tmp_path)
    assert report['total_nonblank_lines'] == 4
    assert report['python_line_percent'] == 50
    assert set(report['languages']) == {'Python', 'TypeScript', 'HTML'}
    assert report['total_bytes'] == sum(f['bytes'] for f in report['files'])


def asset():
    return ASSET_DIR / BODIES[0]


@pytest.mark.parametrize('body', BODIES)
def test_bundled_avatar_bodies_are_self_contained_and_within_budget(body):
    report = verify(ASSET_DIR / body)
    assert report['external_uris'] == 0
    assert report['meshes'] > 0
    assert report['bytes'] <= 10_000_000


@pytest.mark.parametrize('mutation', ['magic', 'size', 'truncated', 'external'])
def test_glb_validation_rejects_corruption_and_network_dependencies(mutation):
    raw = asset().read_bytes()
    if mutation == 'magic':
        raw = b'BAD!' + raw[4:]
    elif mutation == 'size':
        raw = raw[:8] + struct.pack('<I', len(raw) + 4) + raw[12:]
    elif mutation == 'truncated':
        raw = raw[:-1]
    else:
        size = struct.unpack_from('<I', raw, 12)[0]
        document = json.loads(raw[20:20 + size])
        document['buffers'][0]['uri'] = 'https://remote.invalid/model.bin'
        body = json.dumps(document).encode()
        body += b' ' * (-len(body) % 4)
        chunks = struct.pack('<I4s', len(body), b'JSON') + body + raw[20 + size:]
        raw = struct.pack('<4sII', b'glTF', 2, len(chunks) + 12) + chunks
    with pytest.raises(ValueError):
        inspect_glb(raw)
