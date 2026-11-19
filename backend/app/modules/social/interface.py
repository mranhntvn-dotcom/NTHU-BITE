"""Canonical relationship/access policy, shared by Social and Together.

Discovery is directed; all content/contact checks deny either restriction.
A restriction owner can deliberately discover only a minimal account shell.
"""

from fastapi import HTTPException
from sqlalchemy import and_, exists, func, or_, select
from sqlalchemy.orm import aliased

from app.modules.auth.models import User
from app.modules.social.models import Block, Follow, Post, PostLike, Reconnection, Restriction


def pair_key(first, second):
    return ":".join(sorted((first, second)))


def hard_blocked(db, first, second):
    return db.get(Block, (first, second)) is not None or db.get(Block, (second, first)) is not None


def blocked(db, first, second):
    return hard_blocked(db, first, second) or restricted(db, first, second)


def restricted(db, first, second):
    return (
        db.get(Restriction, (first, second)) is not None
        or db.get(Restriction, (second, first)) is not None
    )


def can_discover(db, viewer, target):
    return not hard_blocked(db, viewer, target) and db.get(Restriction, (target, viewer)) is None


def active_follow(db, first, second):
    row = db.get(Follow, (first, second))
    return bool(row and row.status == "active" and not blocked(db, first, second))


def are_friends(db, first, second):
    return active_follow(db, first, second) and active_follow(db, second, first)


def require_friend(db, first, second):
    if not are_friends(db, first, second):
        raise HTTPException(403, "Mutual approved follows are required")


def can_view_profile(db, viewer, target):
    account = db.get(User, target)
    return bool(
        account
        and (
            viewer == target
            or (
                not blocked(db, viewer, target)
                and (not account.is_private or active_follow(db, viewer, target))
            )
        )
    )


def can_follow(db, viewer, target):
    return viewer != target and db.get(User, target) is not None and not blocked(db, viewer, target)


def can_request_reconnection(db, viewer, target):
    return (
        db.get(User, target) is not None
        and not hard_blocked(db, viewer, target)
        and db.get(Restriction, (viewer, target)) is not None
        and db.get(Restriction, (target, viewer)) is None
    )


def follow_expression(viewer, author):
    return exists(
        select(Follow.owner_id).where(
            Follow.owner_id == viewer, Follow.target_id == author, Follow.status == "active"
        )
    )


def friends_expression(viewer, author):
    reverse = aliased(Follow)
    return and_(
        follow_expression(viewer, author),
        exists(
            select(reverse.owner_id).where(
                reverse.owner_id == author, reverse.target_id == viewer, reverse.status == "active"
            )
        ),
    )


def pair_expression(model, viewer, author):
    return exists(
        select(model.owner_id).where(
            or_(
                and_(model.owner_id == viewer, model.target_id == author),
                and_(model.owner_id == author, model.target_id == viewer),
            )
        )
    )


def unblocked_expression(viewer, author):
    return and_(
        ~pair_expression(Block, viewer, author), ~pair_expression(Restriction, viewer, author)
    )


def discoverable_expression(viewer, author):
    return and_(
        ~pair_expression(Block, viewer, author),
        ~exists(
            select(Restriction.owner_id).where(
                Restriction.owner_id == author, Restriction.target_id == viewer
            )
        ),
    )


def profile_expression(viewer, author):
    return or_(
        author == viewer,
        and_(
            unblocked_expression(viewer, author),
            or_(
                follow_expression(viewer, author),
                exists(select(User.id).where(User.id == author, User.is_private.is_(False))),
            ),
        ),
    )


def readable_post(viewer):
    return or_(
        Post.owner_id == viewer,
        and_(
            profile_expression(viewer, Post.owner_id),
            or_(
                Post.visibility == "public",
                and_(Post.visibility == "friends", friends_expression(viewer, Post.owner_id)),
            ),
        ),
    )


def post_activity_expression(viewer, identifier):
    return exists(select(Post.id).where(Post.id == identifier, readable_post(viewer)))


def connection_activity_expression(viewer, actor, kind):
    incoming = exists(
        select(Follow.owner_id).where(
            Follow.owner_id == actor, Follow.target_id == viewer, Follow.status == "pending"
        )
    )
    return or_(
        and_(kind == "friend_request", incoming),
        and_(kind == "friend_accepted", friends_expression(viewer, actor)),
        and_(kind == "follow", follow_expression(actor, viewer)),
        and_(kind == "follow_approved", follow_expression(viewer, actor)),
    )


def accept_mutual_follows(db, first, second):
    """Only use after explicit reconnect consent by both accounts."""
    for owner, target in ((first, second), (second, first)):
        row = db.get(Follow, (owner, target))
        if row:
            row.status = "active"
        else:
            db.add(Follow(owner_id=owner, target_id=target, status="active"))
    db.flush()


def pending_reconnection(db, owner, target):
    row = db.get(Reconnection, (owner, target))
    return bool(row and row.status == "pending" and can_request_reconnection(db, owner, target))


def reconnection_activity_expression(viewer, actor):
    return and_(~pair_expression(Block, viewer, actor),
        ~exists(select(Restriction.owner_id).where(Restriction.owner_id == viewer,
                                                 Restriction.target_id == actor)),
        exists(select(Restriction.owner_id).where(Restriction.owner_id == actor,
                                                 Restriction.target_id == viewer)),
        exists(select(Reconnection.owner_id).where(Reconnection.owner_id == actor,
               Reconnection.target_id == viewer, Reconnection.status == "pending")))


def photo_activity_times(db, user_id):
    """Own persisted photo events for Club scoring; never expose captions or media.

    Deleting a post removes its activity credit. Text-only questions and polls do
    not qualify; private photos still count without widening readership.
    """
    return list(db.scalars(select(Post.created_at).where(
        Post.owner_id == user_id, Post.media_key != ""
    )))

def profile_totals(db, user_id):
    """Own profile totals from canonical active relationships and received likes."""

    def count_follow(condition, other):
        return (
            db.scalar(
                select(func.count())
                .select_from(Follow)
                .where(
                    condition,
                    Follow.status == "active",
                    unblocked_expression(user_id, other),
                )
            )
            or 0
        )

    return {
        "following": count_follow(Follow.owner_id == user_id, Follow.target_id),
        "followers": count_follow(Follow.target_id == user_id, Follow.owner_id),
        "likes": db.scalar(
            select(func.count())
            .select_from(PostLike)
            .join(Post, Post.id == PostLike.post_id)
            .where(
                Post.owner_id == user_id,
                unblocked_expression(user_id, PostLike.user_id),
            )
        )
        or 0,
    }
