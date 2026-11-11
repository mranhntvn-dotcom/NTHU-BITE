"""Small transactional integration surface for existing modules."""

from fastapi import HTTPException


def reconcile(db, user_id):
    """Caller holds the SQLite write lock and owns commit/rollback."""
    from app.modules.progression.service import synchronize

    synchronize(db, user_id)


def require_unlocked(db, user_id, appearance):
    """Use for every persisted appearance/outfit; decoding alone grants no ownership."""
    from app.modules.progression.models import Unlock
    from app.modules.progression.rules import UNLOCKS

    reconcile(db, user_id)
    for selected in appearance.get("clothing", {}).values():
        if selected is None:
            continue
        key = f"{selected['item']}:{selected['color']}"
        if key in UNLOCKS and db.get(Unlock, (user_id, key)) is None:
            raise HTTPException(422, "This item is locked. " + UNLOCKS[key][2])


def xp_total(db, user_id):
    from app.modules.progression.service import balances, synchronize

    synchronize(db, user_id)
    return balances(db, user_id)[0]
