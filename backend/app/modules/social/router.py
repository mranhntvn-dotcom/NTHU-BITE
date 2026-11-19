import time
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from sqlalchemy import and_, exists, func, or_, select

from app.core.database import get_db
from app.core.media import delete_image, media_path, save_image
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.auth.interface import account_name, visible_avatar_path
from app.modules.capture.interface import ticket_for
from app.modules.food.interface import dish_label, shop_reference, validate_reference, venue
from app.modules.notifications.interface import emit, invalidate_target
from app.modules.social.interface import (
    active_follow,
    friends_expression,
    readable_post,
    unblocked_expression,
)
from app.modules.social.models import Comment, Follow, PollOption, PollVote, Post, PostLike
from app.modules.social.schemas import (
    AudienceInput,
    CommentInput,
    CommentResponse,
    FeedPage,
    FeedPulse,
    PollOptionResponse,
    PollResponse,
    PostInput,
    PostResponse,
    VoteInput,
)

router = APIRouter(
    prefix="/social",
    tags=["social"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 413, 422)},
)


def lock(db):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")


def readable(viewer):
    return readable_post(viewer)


def find_post(db, identifier, user):
    row = db.scalar(select(Post).where(Post.id == identifier, readable(user.id)))
    if row is None:
        raise HTTPException(404, "Post unavailable")
    return row


def own_post(db, identifier, user):
    row = find_post(db, identifier, user)
    if row.owner_id != user.id:
        raise HTTPException(404, "Post unavailable")
    return row


def present(db, post, viewer):
    def count(model):
        query = select(func.count()).select_from(model).where(model.post_id == post.id)
        return db.scalar(query) or 0

    poll = None
    if post.purpose == "poll":
        selected = db.get(PollVote, (post.id, viewer.id))
        totals = (
            dict(
                db.execute(
                    select(PollVote.option_id, func.count())
                    .where(PollVote.post_id == post.id)
                    .group_by(PollVote.option_id)
                ).all()
            )
            if selected
            else {}
        )
        options = list(
            db.scalars(
                select(PollOption)
                .where(PollOption.post_id == post.id)
                .order_by(PollOption.position)
            )
        )
        poll = PollResponse(
            selected_id=selected.option_id if selected else None,
            total_votes=sum(totals.values()) if selected else None,
            options=[
                PollOptionResponse(
                    id=o.id, label=o.label, votes=totals.get(o.id, 0) if selected else None
                )
                for o in options
            ],
        )
    canteen = venue(db, post.canteen_id) if post.canteen_id else None
    shop = shop_reference(db, post.shop_id, post.canteen_id)
    dish = dish_label(db, post.dish_id)
    return PostResponse(
        id=post.id,
        caption=post.caption,
        created_at=post.created_at,
        dish_id=post.dish_id,
        canteen_id=post.canteen_id,
        visibility=post.visibility,
        owner_id=post.owner_id,
        author_name=account_name(db, post.owner_id),
        author_avatar_path=visible_avatar_path(db, viewer.id, post.owner_id),
        following_author=active_follow(db, viewer.id, post.owner_id),
        image_path=f"/social/posts/{post.id}/image" if post.media_key else None,
        purpose=post.purpose,
        shop_id=post.shop_id,
        canteen_name=canteen.name if canteen else None,
        shop_name=shop.name if shop else None,
        liked=db.get(PostLike, (post.id, viewer.id)) is not None,
        likes_count=count(PostLike),
        comments_count=count(Comment),
        poll=poll,
        verdict=post.verdict,
        dish_name=dish[0] if dish else None,
        dish_price_twd=dish[1] if dish else None,
        photo_source=post.photo_source,
    )


@router.get("/posts", response_model=list[PostResponse])
def feed(
    db=Depends(get_db),
    user=Depends(current_user),
    scope: Literal["own", "following", "friends", "community"] = "own",
    offset: int = Query(0, ge=0, le=100000),
    limit: int = Query(20, ge=1, le=50),
):
    filters = [readable(user.id)]
    if scope == "own":
        filters.append(Post.owner_id == user.id)
    elif scope == "community":
        filters.append(Post.visibility == "public")
    elif scope == "friends":
        filters.extend([friends_expression(user.id, Post.owner_id), Post.visibility != "private"])
    else:
        filters.extend(
            [
                Post.visibility == "public",
                exists(
                    select(Follow.owner_id).where(
                        Follow.owner_id == user.id,
                        Follow.target_id == Post.owner_id,
                        Follow.status == "active",
                    )
                ),
            ]
        )
    return [
        present(db, p, user)
        for p in db.scalars(
            select(Post)
            .where(*filters)
            .order_by(Post.created_at.desc(), Post.id)
            .offset(offset)
            .limit(limit)
        )
    ]


def board_filters(viewer, tab):
    """Lunch Board tabs over the same audience rules as /posts: newest first, never re-ranked."""
    filters = [readable(viewer)]
    if tab == "friends":
        filters.extend([friends_expression(viewer, Post.owner_id), Post.visibility != "private"])
    else:
        # For you: your friends, the people you follow and the campus community.
        filters.append(or_(Post.owner_id == viewer, Post.visibility != "private"))
    return filters


def parse_cursor(value):
    try:
        stamp, identifier = value.split(":", 1)
        stamp = int(stamp)
        if not 0 <= stamp <= 2**63 - 1:
            raise ValueError
        return stamp, str(uuid.UUID(identifier))
    except (ValueError, AttributeError):
        raise HTTPException(422, "Invalid feed cursor") from None


@router.get("/feed", response_model=FeedPage)
def board(
    db=Depends(get_db),
    user=Depends(current_user),
    tab: Literal["for_you", "friends"] = "for_you",
    before: str | None = Query(None, max_length=60),
    limit: int = Query(20, ge=1, le=50),
):
    filters = board_filters(user.id, tab)
    if before:
        stamp, identifier = parse_cursor(before)
        filters.append(
            or_(Post.created_at < stamp, and_(Post.created_at == stamp, Post.id > identifier))
        )
    rows = list(
        db.scalars(
            select(Post)
            .where(*filters)
            .order_by(Post.created_at.desc(), Post.id)
            .limit(limit + 1)
        )
    )
    more = len(rows) > limit
    rows = rows[:limit]
    return FeedPage(
        items=[present(db, p, user) for p in rows],
        next_cursor=f"{rows[-1].created_at}:{rows[-1].id}" if more else None,
    )


@router.get("/feed/pulse", response_model=FeedPulse)
def pulse(
    db=Depends(get_db),
    user=Depends(current_user),
    tab: Literal["for_you", "friends"] = "for_you",
    since: int = Query(ge=0, le=2**40),
):
    """How many newer posts exist, for the "new posts" pill; your own posts do not count."""
    count = db.scalar(
        select(func.count())
        .select_from(Post)
        .where(*board_filters(user.id, tab), Post.created_at > since, Post.owner_id != user.id)
    )
    return FeedPulse(count=min(count or 0, 99))


@router.get("/posts/{identifier}", response_model=PostResponse)
def detail(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    return present(db, find_post(db, identifier, user), user)


@router.post("/posts", response_model=PostResponse, status_code=201)
def create(data: PostInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    validate_reference(db, data.dish_id, data.canteen_id)
    shop_reference(db, data.shop_id, data.canteen_id)
    ticket = None
    if data.capture_ticket:
        ticket = ticket_for(db, data.capture_ticket, user.id, data.purpose)
        if ticket.target_id:
            return present(db, find_post(db, ticket.target_id, user), user)
    key = save_image(data.image_base64, aspect_ratio=4 / 5) if data.image_base64 else ""
    post = Post(id=str(uuid.uuid4()), owner_id=user.id, caption=data.caption,
                media_key=key, dish_id=data.dish_id, canteen_id=data.canteen_id,
                visibility=data.visibility, created_at=int(time.time()),
                purpose=data.purpose, shop_id=data.shop_id, verdict=data.verdict,
                photo_source=data.photo_source if data.image_base64 else None)
    db.add(post)
    if ticket:
        ticket.target_id = post.id
    try:
        db.flush()
        for index, label in enumerate(data.poll_options):
            db.add(PollOption(id=str(uuid.uuid4()), post_id=post.id, label=label, position=index))
        from app.modules.progression.interface import reconcile
        reconcile(db, user.id)
        db.commit()
    except Exception:
        db.rollback()
        if key:
            delete_image(key)
        raise
    return present(db, post, user)


@router.patch("/posts/{identifier}/audience", response_model=PostResponse)
def audience(identifier: str, data: AudienceInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    post = own_post(db, identifier, user)
    post.visibility = data.visibility
    db.commit()
    return present(db, post, user)


@router.post("/posts/{identifier}/like", response_model=PostResponse)
def like(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    post = find_post(db, identifier, user)
    if db.get(PostLike, (identifier, user.id)) is None:
        db.add(PostLike(post_id=identifier, user_id=user.id))
        emit(db, post.owner_id, user.id, "like", "post", identifier)
    db.commit()
    return present(db, post, user)


@router.delete("/posts/{identifier}/like", response_model=PostResponse)
def unlike(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    post = find_post(db, identifier, user)
    row = db.get(PostLike, (identifier, user.id))
    if row:
        db.delete(row)
    invalidate_target(db, "post", identifier, kind="like", actor=user.id)
    db.commit()
    return present(db, post, user)


@router.post("/posts/{identifier}/vote", response_model=PostResponse)
def vote(identifier: str, data: VoteInput, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    post = find_post(db, identifier, user)
    option = db.get(PollOption, data.option_id)
    if post.purpose != "poll" or option is None or option.post_id != post.id:
        raise HTTPException(422, "Choose an option from this poll")
    row = db.get(PollVote, (identifier, user.id))
    if row is None:
        db.add(PollVote(post_id=identifier, user_id=user.id, option_id=option.id))
    else:
        row.option_id = option.id
    db.commit()
    return present(db, post, user)


def present_comment(db, row, viewer):
    return CommentResponse(id=row.id, owner_id=row.owner_id,
        author_name=account_name(db, row.owner_id), text=row.text, created_at=row.created_at,
        author_avatar_path=visible_avatar_path(db, viewer.id, row.owner_id))


@router.get("/posts/{identifier}/comments", response_model=list[CommentResponse])
def comments(identifier: str, db=Depends(get_db), user=Depends(current_user),
             offset: int = Query(0, ge=0, le=100000), limit: int = Query(20, ge=1, le=50)):
    find_post(db, identifier, user)
    return [present_comment(db, r, user) for r in db.scalars(select(Comment).where(
        Comment.post_id == identifier, unblocked_expression(user.id, Comment.owner_id))
        .order_by(Comment.created_at, Comment.id).offset(offset).limit(limit))]


@router.post("/posts/{identifier}/comments", response_model=CommentResponse, status_code=201)
def add_comment(identifier: str, data: CommentInput,
                db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    post = find_post(db, identifier, user)
    row = Comment(id=str(uuid.uuid4()), owner_id=user.id, post_id=identifier,
                  text=data.text, created_at=int(time.time()))
    db.add(row)
    emit(db, post.owner_id, user.id, "comment", "post", identifier, detail_id=row.id)
    db.commit()
    return present_comment(db, row, user)


@router.get("/posts/{identifier}/comments/{comment_id}", response_model=CommentResponse)
def comment_detail(identifier: str, comment_id: str,
                   db=Depends(get_db), user=Depends(current_user)):
    find_post(db, identifier, user)
    row = db.scalar(select(Comment).where(Comment.id == comment_id, Comment.post_id == identifier,
                                        unblocked_expression(user.id, Comment.owner_id)))
    if row is None:
        raise HTTPException(404, "Comment unavailable")
    return present_comment(db, row, user)


@router.delete("/posts/{identifier}/comments/{comment_id}", status_code=204)
def remove_comment(identifier: str, comment_id: str,
                   db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    find_post(db, identifier, user)
    row = db.get(Comment, comment_id)
    if row is None or row.post_id != identifier or row.owner_id != user.id:
        raise HTTPException(404, "Comment unavailable")
    invalidate_target(db, "post", identifier, detail_id=comment_id)
    db.delete(row)
    db.commit()
    return Response(status_code=204)


@router.get("/posts/{identifier}/image")
def image(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    post = find_post(db, identifier, user)
    if not post.media_key:
        raise HTTPException(404, "This post has no photo")
    path = media_path(post.media_key)
    if not path.is_file():
        raise HTTPException(404, "Photo unavailable")
    return FileResponse(path, media_type="image/jpeg")


@router.delete("/posts/{identifier}", status_code=204)
def delete(identifier: str, db=Depends(get_db), user=Depends(current_user)):
    lock(db)
    post = own_post(db, identifier, user)
    key = post.media_key
    invalidate_target(db, "post", identifier)
    db.delete(post)
    db.commit()
    if key:
        delete_image(key)
    return Response(status_code=204)
