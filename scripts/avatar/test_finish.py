"""Contract and budget checks without Blender."""
from copy import deepcopy
from pathlib import Path

import pytest
from blender.glb import Glb, repack
from blender.settings import PILOTS
from compare_glb import MAX_BYTES, MAX_TRIANGLES, differences, validate_budget, validate_skin
from writer import Writer


@pytest.fixture
def contract():
    return {
        'meshes': [{'name': 'Top_hoodie', 'extras': {'targetNames': ['width']},
                    'primitives': [{'material': 0}]}],
        'nodes': [{'name': 'root'}, {'name': 'head'}],
        'skins': [{'joints': [0, 1]}],
        'animations': [{'name': 'Idle'}],
        'materials': [{'name': 'Top'}],
    }


@pytest.mark.parametrize(('field', 'change'), [
    ('mesh names', lambda d: d['meshes'][0].update(name='Top')),
    ('joint names/order', lambda d: d['skins'][0]['joints'].reverse()),
    ('joint names/order', lambda d: d['nodes'][1].update(name='neck')),
    ('animation clip names', lambda d: d['animations'][0].update(name='idle')),
    ('morph target names', lambda d: d['meshes'][0]['extras']['targetNames'].clear()),
    ('material names', lambda d: d['materials'][0].update(name='Print')),
])
def test_differences(contract, field, change):
    edited = deepcopy(contract)
    assert differences(contract, edited) == []
    change(edited)
    assert any(diff.startswith(field) for diff in differences(contract, edited))


def test_budget():
    validate_budget(MAX_BYTES, MAX_TRIANGLES)
    with pytest.raises(ValueError, match='budget'):
        validate_budget(MAX_BYTES + 1, MAX_TRIANGLES)
    with pytest.raises(ValueError, match='budget'):
        validate_budget(MAX_BYTES, MAX_TRIANGLES + 1)


@pytest.mark.parametrize('weights', [(255, 0, 0, 0), (154, 101, 0, 0)])
def test_skin_accepts_normalized_bytes(weights):
    validate_skin([(0, 1, 0, 0)], [weights], 2)


@pytest.mark.parametrize(('joints', 'weights'), [
    ([(0, 1, 0, 0)], []),
    ([(0, 1, 0, 0)], [(0, 0, 0, 0)]),
    ([(0, 1, 0, 0)], [(128, 128, 0, 0)]),
    ([(0, 2, 0, 0)], [(128, 127, 0, 0)]),
])
def test_skin_rejects_missing_or_invalid_weights(joints, weights):
    with pytest.raises(ValueError, match='skin'):
        validate_skin(joints, weights, 2)


def test_pilot_scope():
    assert set(PILOTS) == {
        'Top_hoodie', 'Outer_varsity', 'Bottom_pleated', 'Shoes_sneakers', 'Bottom_cargo',
    }
    assert all(.002 <= thickness <= .004 and 0 < bevel < thickness and trim in materials
               for thickness, bevel, materials, trim in PILOTS.values())


def test_repack_preserves_sparse_morph_and_quantized_normals(tmp_path):
    writer = Writer(None, '')
    writer.view(b'unreferenced')
    morph = writer.morph([(0, 0, 0)] * 3 + [(0, .25, 0)])
    normal = writer.normals_i8([(0, 1, 0)] * 4)
    image = writer.view(b'original image')
    writer.doc['images'].append({'name': 'test', 'bufferView': image})
    raw = tmp_path / 'before.glb'
    raw.write_bytes(writer.finish())

    source = Glb(raw)
    destination = Writer(None, '')
    destination.doc = deepcopy(source.doc)
    result = tmp_path / 'after.glb'
    result.write_bytes(repack(source, destination))

    output = Glb(result)
    assert len(output.doc['bufferViews']) == len(source.doc['bufferViews']) - 1
    assert output.rows(morph) == [(0, 0, 0)] * 3 + [(0, .25, 0)]
    assert output.rows(normal) == [(0, 127, 0)] * 4
    assert output.view(output.doc['images'][0]['bufferView']) == b'original image'


@pytest.mark.parametrize('body', ['boy', 'girl'])
def test_published_hair_has_a_crown_highlight_and_restored_fit(body):
    assets = Path(__file__).resolve().parents[2] / 'apps/client/assets/avatar'
    asset = Glb(assets / f'bite-avatar-{body}.glb')
    assert 'biteFitFinish' not in asset.doc['asset']['extras']
    for style in ('short', 'messy', 'bob', 'long', 'twintails', 'black_swordsman',
                  'knight_long', 'swept_spiky'):
        mesh = next(mesh for mesh in asset.doc['meshes'] if mesh['name'] == f'Hair_{style}')
        attrs = mesh['primitives'][0]['attributes']
        coords = asset.rows(attrs['POSITION'])
        uv = asset.rows(attrs['TEXCOORD_0'])
        crown = [(p, v) for p, (_, v) in zip(coords, uv, strict=True) if p[1] > 1.1]
        # The existing Hair atlas samples white close to V=1 and dark shades farther down.
        for front in (False, True):
            side = [v for (_, _, z), v in crown if (z > 0) == front]
            assert sum(v > .985 for v in side) > 40, style
            assert sum(v < .82 for v in side) > 40, style
