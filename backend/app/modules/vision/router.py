from fastapi import APIRouter, Depends, HTTPException
from PIL import Image

from app.core.database import get_db
from app.core.rate_limit import AuthLimiter, RateLimitExceeded
from app.core.security import current_user
from app.modules.vision.receipt import ReceiptSettings, ReceiptUnavailable, match, read_receipt
from app.modules.vision.schemas import (
    ReceiptInput,
    ReceiptItem,
    ReceiptResponse,
    RecognizeInput,
    RecognizeResponse,
)
from app.modules.vision.service import decode_image, get_recognizer, recognize

router = APIRouter(prefix="/vision", tags=["vision"])
vision_limiter = AuthLimiter(limit=20, window=60)


def check_rate(user=Depends(current_user)):
    try:
        vision_limiter.check(user.id)
    except RateLimitExceeded:
        raise HTTPException(429, "Too many recognition requests. Try again in a minute.") from None
receipt_limiter = AuthLimiter(limit=6, window=60)


def check_receipt_rate(user=Depends(current_user)):
    try:
        receipt_limiter.check(user.id)
    except RateLimitExceeded:
        raise HTTPException(429, "Too many receipt requests. Try again in a minute.") from None


def validated_image(data: RecognizeInput | ReceiptInput):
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


@router.post("/receipt", response_model=ReceiptResponse, dependencies=[Depends(check_receipt_rate)])
def read_receipt_items(data: ReceiptInput, image=Depends(validated_image), db=Depends(get_db)):
    settings = ReceiptSettings()
    if not settings.enabled:
        raise HTTPException(503, "Receipt reading is not enabled on this server.")
    try:
        raw = read_receipt(image, settings)
    except ReceiptUnavailable:
        raise HTTPException(
            502, "Could not read the receipt right now. Try again or pick from a canteen."
        ) from None
    items = [ReceiptItem(**item.model_dump(), candidates=match(db, item, raw.store))
             for item in raw.items]
    return ReceiptResponse(
        status="ok" if items else "unreadable", store=raw.store, total_twd=raw.total_twd,
        items=items, provider="agy",
    )
