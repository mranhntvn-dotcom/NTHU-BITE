import time
import uuid
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from sqlalchemy import and_, exists, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.media import delete_image, media_path, save_image
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.auth.interface import account_name
from app.modules.food.interface import validate_reference
from app.modules.social.interface import friends_expression, unblocked_expression
from app.modules.social.models import Follow, Post
from app.modules.social.schemas import AudienceInput, PostInput, PostResponse

router = APIRouter(prefix="/social", tags=["social"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 413, 422)},
)


def present(db, post, viewer):
    return PostResponse(id=post.id, caption=post.caption, created_at=post.created_at,
                        dish_id=post.dish_id, canteen_id=post.canteen_id,
                        visibility=post.visibility, owner_id=post.owner_id,
                        author_name=account_name(db, post.owner_id),
                        following_author=db.get(Follow, (viewer.id, post.owner_id)) is not None,
                        image_path=f"/social/posts/{post.id}/image")


def readable(viewer):
    return or_(Post.owner_id == viewer, and_(unblocked_expression(viewer, Post.owner_id),
        or_(Post.visibility == "public", and_(Post.visibility == "friends",
            friends_expression(viewer, Post.owner_id)))))


def own_post(db, identifier, user):
    post = db.get(Post, identifier)
    if post is None or post.owner_id != user.id:
        raise HTTPException(404, "Post unavailable")
    return post


@router.get("/posts", response_model=list[PostResponse])
def feed(db: Session = Depends(get_db), user=Depends(current_user),
         scope: Literal["own", "following", "friends", "community"] = "own",
         offset: int = Query(0, ge=0, le=100000), limit: int = Query(20, ge=1, le=50)):
    filters = [readable(user.id)]
    if scope == "own":
        filters.append(Post.owner_id == user.id)
    elif scope == "community":
        filters.append(Post.visibility == "public")
    elif scope == "friends":
        filters.extend([friends_expression(user.id, Post.owner_id), Post.visibility != "private"])
    else:
        filters.extend([Post.visibility == "public", exists(select(Follow.owner_id).where(
            Follow.owner_id == user.id, Follow.target_id == Post.owner_id))])
    return [present(db, p, user) for p in db.scalars(select(Post).where(*filters)
            .order_by(Post.created_at.desc(), Post.id).offset(offset).limit(limit))]


@router.post("/posts", response_model=PostResponse, status_code=201)
def create(data: PostInput, db: Session = Depends(get_db), user=Depends(current_user)):
    validate_reference(db, data.dish_id, data.canteen_id)
    key = save_image(data.image_base64)
    post = Post(id=str(uuid.uuid4()), owner_id=user.id, caption=data.caption.strip(),
                media_key=key, dish_id=data.dish_id, canteen_id=data.canteen_id,
                visibility=data.visibility, created_at=int(time.time()))
    db.add(post)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        delete_image(key)
        raise HTTPException(422, "Dish or canteen reference is unavailable") from None
    except Exception:
        db.rollback()
        delete_image(key)
        raise
    return present(db, post, user)


@router.patch("/posts/{identifier}/audience", response_model=PostResponse)
def audience(identifier: str, data: AudienceInput, db: Session = Depends(get_db),
             user=Depends(current_user)):
    post = own_post(db, identifier, user)
    post.visibility = data.visibility
    db.commit()
    return present(db, post, user)


@router.get("/posts/{identifier}/image")
def image(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    post = db.scalar(select(Post).where(Post.id == identifier, readable(user.id)))
    if post is None:
        raise HTTPException(404, "Post unavailable")
    path = media_path(post.media_key)
    if not path.is_file():
        raise HTTPException(404, "Photo unavailable")
    return FileResponse(path, media_type="image/jpeg")


@router.delete("/posts/{identifier}", status_code=204)
def delete(identifier: str, db: Session = Depends(get_db), user=Depends(current_user)):
    post = own_post(db, identifier, user)
    key = post.media_key
    db.delete(post)
    db.commit()
    delete_image(key)
    return Response(status_code=204)
