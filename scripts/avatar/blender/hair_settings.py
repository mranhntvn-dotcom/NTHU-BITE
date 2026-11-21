"""Append-only hair meshes and the existing primitives owned by the hair bake."""

HAIR_REVISION = 2
REBUILT_HAIR = frozenset(f'Hair_{style}' for style in (
    'short', 'messy', 'bob', 'long', 'twintails', 'black_swordsman',
))
NEW_HAIR = ('Hair_knight_long', 'Hair_swept_spiky')
