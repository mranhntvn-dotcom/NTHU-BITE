"""Module-facing activity visibility and camera eligibility."""

import time

from fastapi import HTTPException
from sqlalchemy import and_, exists, or_, select

from app.core.config import settings
from app.modules.social.interface import are_friends, blocked, friends_expression
from app.modules.together.models import TogetherSession


def activity_expression(viewer, identifier, kind):
    participant = or_(TogetherSession.inviter_id == viewer, TogetherSession.invitee_id == viewer)
    partner = or_(
        and_(
            TogetherSession.inviter_id == viewer,
            friends_expression(viewer, TogetherSession.invitee_id),
        ),
        and_(
            TogetherSession.invitee_id == viewer,
            friends_expression(viewer, TogetherSession.inviter_id),
        ),
    )
    return exists(
        select(TogetherSession.id).where(
            TogetherSession.id == identifier,
            participant,
            or_(~kind.in_(["memory", "meal_photo"]), partner),
        )
    )


def camera_session(db, identifier, user_id, now):
    row = db.get(TogetherSession, identifier)
    if row is None or user_id not in (row.inviter_id, row.invitee_id):
        raise HTTPException(404, "Session unavailable")
    if not are_friends(db, row.inviter_id, row.invitee_id):
        raise HTTPException(403, "Accepted friendship is required")
    if row.confirmation_mode == "test" and settings.together_gps_enabled:
        raise HTTPException(409, "Dorm testing is disabled. Cancel and create a GPS meal")
    if (
        row.policy_version != 2
        or row.status != "accepted"
        or row.gps_verified_at is None
        or now - row.gps_verified_at > 600
    ):
        raise HTTPException(409, "Both people must confirm recently before taking photos")
    return row


def promote_friend_connection(db, first, second):
    from sqlalchemy import delete

    from app.modules.social.interface import pair_key
    from app.modules.together.community_models import Conversation, MatchConnection, MatchSlot

    rows = db.scalars(
        select(MatchConnection)
        .join(Conversation, MatchConnection.conversation_id == Conversation.id)
        .where(Conversation.pair_key == pair_key(first, second), MatchConnection.status == "active")
    )
    for row in rows:
        row.status = "friends"
        db.execute(delete(MatchSlot).where(MatchSlot.connection_id == row.id))


def leave_membership(db, conversation, user_id, now):
    from app.modules.together.community_models import Activity, Member

    member = db.get(Member, (conversation.id, user_id))
    if not member or member.left_at is not None:
        return
    from app.modules.together.party_models import Party

    party = db.scalar(select(Party).where(Party.conversation_id == conversation.id,
                                         Party.owner_id == user_id))
    if party is not None:
        # Blocks/restrictions can remove a host outside the lobby. Never leave
        # an open table with an absent host or transfer meal-host authority.
        party.status = "cancelled"
    member.left_at = now
    db.flush()
    remaining = list(
        db.scalars(
            select(Member)
            .where(Member.conversation_id == conversation.id, Member.left_at.is_(None))
            .order_by(Member.joined_at, Member.user_id)
        )
    )
    if conversation.owner_id == user_id:
        if remaining:
            # Deterministic succession: admins first, then oldest member, then stable ID.
            successor = sorted(
                remaining, key=lambda r: (r.role != "admin", r.joined_at, r.user_id)
            )[0]
            conversation.owner_id, successor.role = successor.user_id, "owner"
        else:
            conversation.status = "archived"
    for row in db.scalars(
        select(Activity).where(
            Activity.conversation_id == conversation.id, Activity.status == "active"
        )
    ):
        row.status = "cancelled"


def end_pair(db, first, second):
    """Atomic cleanup; the caller persists the restriction/block and owns the transaction."""
    import time

    from sqlalchemy import delete, update

    from app.modules.social.interface import pair_key
    from app.modules.together.community_models import (
        Activity,
        Conversation,
        GroupInvitation,
        MatchConnection,
        MatchSlot,
        Meal,
        Member,
        Swipe,
    )
    from app.modules.together.models import Streak

    key, now = pair_key(first, second), int(time.time())
    db.execute(update(Swipe).where(
        ((Swipe.actor_id == first) & (Swipe.target_id == second))
        | ((Swipe.actor_id == second) & (Swipe.target_id == first))
    ).values(invalidated=True))
    for row in db.scalars(select(Conversation).where(Conversation.pair_key == key)):
        row.status = "closed"
        for match in db.scalars(
            select(MatchConnection).where(MatchConnection.conversation_id == row.id)
        ):
            match.status = "ended"
            db.execute(delete(MatchSlot).where(MatchSlot.connection_id == match.id))
        for meal in db.scalars(
            select(Meal).where(
                Meal.conversation_id == row.id, Meal.status.in_(["pending", "confirmed"])
            )
        ):
            meal.status = "cancelled"
        for activity in db.scalars(
            select(Activity).where(Activity.conversation_id == row.id, Activity.status == "active")
        ):
            activity.status = "cancelled"
    shared = []
    for group in db.scalars(
        select(Conversation).where(Conversation.kind == "group", Conversation.status == "active")
    ):
        a, b = db.get(Member, (group.id, first)), db.get(Member, (group.id, second))
        if a and b and a.left_at is None and b.left_at is None:
            shared.append(group.id)
            leave_membership(db, group, first, now)
            # Cancel future shared plans; preserve past attendance/history.
            for meal in db.scalars(
                select(Meal).where(
                    Meal.conversation_id == group.id, Meal.status.in_(["pending", "confirmed"])
                )
            ):
                meal.status = "cancelled"
        for invite in db.scalars(
            select(GroupInvitation).where(
                GroupInvitation.conversation_id == group.id, GroupInvitation.status == "pending"
            )
        ):
            if (
                {invite.inviter_id, invite.user_id} == {first, second}
                or (invite.user_id == first and b and b.left_at is None)
                or (invite.user_id == second and a and a.left_at is None)
            ):
                invite.status = "cancelled"
    for meal in db.scalars(
        select(TogetherSession).where(
            TogetherSession.pair_key == key, TogetherSession.status.in_(["invited", "accepted"])
        )
    ):
        meal.status = "cancelled"
    streak = db.get(Streak, key)
    if streak:
        streak.count, streak.last_credit_at = 0, None


def can_message(db, viewer, conversation):
    from app.modules.together.community_models import (
        MatchConnection,
        Member,
        MessageRequest,
        SwipePair,
    )

    if conversation is None or conversation.status != "active":
        return False
    member = db.get(Member, (conversation.id, viewer))
    if member is None or member.left_at is not None:
        return False
    if conversation.kind == "group":
        others = db.scalars(
            select(Member.user_id).where(
                Member.conversation_id == conversation.id,
                Member.left_at.is_(None),
                Member.user_id != viewer,
            )
        )
        return all(not blocked(db, viewer, other) for other in others)
    first, second = conversation.pair_key.split(":")
    if blocked(db, first, second):
        return False
    pair = db.get(SwipePair, (first, second))
    if pair and pair.ended_at is not None:
        match = db.get(MatchConnection, pair.connection_id)
        if match.conversation_id == conversation.id:
            return False
    request = db.get(MessageRequest, conversation.id)
    if request is not None and request.status in ("pending", "accepted"):
        return True
    return (
        are_friends(db, first, second)
        or db.scalar(
            select(MatchConnection.id).where(
                MatchConnection.conversation_id == conversation.id,
                MatchConnection.status == "active",
            )
        )
        is not None
    )


def can_invite_to_group(db, inviter, target, conversation):
    from app.modules.together.community_models import Member

    return are_friends(db, inviter, target) and all(
        not blocked(db, target, other)
        for other in db.scalars(
            select(Member.user_id).where(
                Member.conversation_id == conversation.id, Member.left_at.is_(None)
            )
        )
    )


def streak_history(db, key):
    from types import SimpleNamespace

    from app.modules.together.community_models import CreditLedger
    from app.modules.together.models import StreakEvent

    rows = list(db.scalars(select(StreakEvent).where(StreakEvent.pair_key == key)))
    rows.extend(
        SimpleNamespace(credited_at=r.credited_at, recovery=bool(r.recovery))
        for r in db.scalars(
            select(CreditLedger).where(CreditLedger.scope_key == key, CreditLedger.credited == 1)
        )
    )
    return rows


def community_activity_expression(viewer, identifier, target_type):
    import time

    from app.modules.social.interface import friends_expression, unblocked_expression
    from app.modules.together.community_models import (
        Conversation,
        GroupInvitation,
        MatchConnection,
        Member,
        MessageRequest,
    )

    # Explicit multi-level correlation prevents an unrelated conversation's friendship
    # from making this notification visible.
    membership = exists(
        select(Member.user_id)
        .where(
            Member.conversation_id == Conversation.id,
            Member.user_id == viewer,
            Member.left_at.is_(None),
        )
        .correlate_except(Member)
    )
    invalid_member = exists(
        select(Member.user_id)
        .where(
            Member.conversation_id == Conversation.id,
            Member.left_at.is_(None),
            ~unblocked_expression(viewer, Member.user_id),
        )
        .correlate_except(Member)
    )
    friend_member = exists(
        select(Member.user_id)
        .where(
            Member.conversation_id == Conversation.id,
            Member.user_id != viewer,
            Member.left_at.is_(None),
            friends_expression(viewer, Member.user_id),
        )
        .correlate_except(Member)
    )
    active_match = exists(
        select(MatchConnection.id)
        .where(
            MatchConnection.conversation_id == Conversation.id, MatchConnection.status == "active"
        )
        .correlate_except(MatchConnection)
    )
    current_inviter = exists(
        select(Member.user_id)
        .where(
            Member.conversation_id == Conversation.id,
            Member.user_id == GroupInvitation.inviter_id,
            Member.left_at.is_(None),
        )
        .correlate_except(Member)
    )
    invitation = exists(
        select(GroupInvitation.user_id)
        .where(
            GroupInvitation.conversation_id == Conversation.id,
            GroupInvitation.user_id == viewer,
            GroupInvitation.status == "pending",
            GroupInvitation.expires_at > int(time.time()),
            current_inviter,
            friends_expression(viewer, GroupInvitation.inviter_id),
        )
        .correlate_except(GroupInvitation)
    )
    # A stranger's first message stays visible to its recipient until they answer it.
    pending_request = exists(
        select(MessageRequest.conversation_id)
        .where(
            MessageRequest.conversation_id == Conversation.id,
            MessageRequest.recipient_id == viewer,
            MessageRequest.status == "pending",
        )
        .correlate_except(MessageRequest)
    )
    return exists(
        select(Conversation.id).where(
            Conversation.id == identifier,
            Conversation.status == "active",
            ~invalid_member,
            or_(
                and_(membership, or_(Conversation.kind == "group", friend_member, active_match,
                                     pending_request)),
                and_(target_type == "group", invitation),
            ),
        )
    )


def party_invite_expression(viewer, identifier):
    """A table invitation stays visible while the table is open and still joinable."""
    from app.modules.together.party_models import Party, PartyInvite

    return exists(
        select(PartyInvite.party_id).join(Party, Party.id == PartyInvite.party_id).where(
            PartyInvite.party_id == identifier,
            PartyInvite.user_id == viewer,
            Party.status == "open",
            Party.scheduled_at >= int(time.time()) - 1800,
        )
    )
