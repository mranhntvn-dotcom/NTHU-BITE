from fastapi import APIRouter, Depends, HTTPException
from PIL import Image

from app.core.database import get_db
from app.core.rate_limit import AuthLimiter, RateLimitExceeded
from app.core.security import current_user
from app.modules.vision.schemas import RecognizeInput, RecognizeResponse
from app.modules.vision.service import decode_image, get_recognizer, recognize

router = APIRouter(prefix="/vision", tags=["vision"])
vision_limiter = AuthLimiter(limit=20, window=60)


def check_rate(user=Depends(current_user)):
    try:
        vision_limiter.check(user.id)
    except RateLimitExceeded:
        raise HTTPException(429, "Too many recognition requests. Try again in a minute.") from None


def validated_image(data: RecognizeInput):
    image: Image.Image = decode_image(data.image_base64)
    try:
        yield image
    finally:
        image.close()


@router.post("/recognize", response_model=RecognizeResponse, dependencies=[Depends(check_rate)])
def recognize_food(
    data: RecognizeInput,
    image=Depends(validated_image),
    recognizer=Depends(get_recognizer),
    db=Depends(get_db),
):
    return recognize(db, image, recognizer, data.venue_id)
