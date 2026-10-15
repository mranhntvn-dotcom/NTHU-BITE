"""Social-owned relationship policy; Together must not import Social tables."""
from fastapi import HTTPException
from sqlalchemy import and_, exists, or_, select

from app.modules.social.models import Block, Follow, Friendship, Post


def pair_key(first, second):
    return ":".join(sorted((first, second)))


def blocked(db, first, second):
    return db.get(Block, (first, second)) is not None or db.get(Block, (second, first)) is not None


def are_friends(db, first, second):
    row = db.get(Friendship, pair_key(first, second))
    return bool(row and row.status == "accepted" and not blocked(db, first, second))


def require_friend(db, first, second):
    if not are_friends(db, first, second):
        raise HTTPException(403, "Accepted friendship is required")


def friends_expression(viewer, author):
    return exists(select(Friendship.pair_key).where(
        Friendship.status == "accepted",
        or_(and_(Friendship.first_id == viewer, Friendship.second_id == author),
            and_(Friendship.second_id == viewer, Friendship.first_id == author))))


def unblocked_expression(viewer, author):
    return ~exists(select(Block.owner_id).where(or_(
        and_(Block.owner_id == viewer, Block.target_id == author),
        and_(Block.owner_id == author, Block.target_id == viewer))))


def readable_post(viewer):
    return or_(Post.owner_id == viewer, and_(unblocked_expression(viewer, Post.owner_id),
        or_(Post.visibility == "public", and_(Post.visibility == "friends",
            friends_expression(viewer, Post.owner_id)))))


def post_activity_expression(viewer, identifier):
    return exists(select(Post.id).where(Post.id == identifier, readable_post(viewer)))


def connection_activity_expression(viewer, actor, kind):
    incoming = exists(select(Friendship.pair_key).where(
        Friendship.status == "pending", Friendship.requester_id == actor,
        or_(and_(Friendship.first_id == viewer, Friendship.second_id == actor),
            and_(Friendship.second_id == viewer, Friendship.first_id == actor))))
    following = exists(select(Follow.owner_id).where(
        Follow.owner_id == actor, Follow.target_id == viewer))
    return or_(and_(kind == "friend_request", incoming),
               and_(kind == "friend_accepted", friends_expression(viewer, actor)),
               and_(kind == "follow", following))
