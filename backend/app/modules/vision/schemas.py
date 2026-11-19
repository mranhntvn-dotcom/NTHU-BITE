from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictInt


class RecognizeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    image_base64: str
    venue_id: StrictInt | None = None


class Candidate(BaseModel):
    dish_id: int
    name: str
    venue: str
    price_twd: int
    kcal: int | None
    confidence: float = Field(ge=0, le=1)


class ReceiptInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    image_base64: str


class ReceiptItem(BaseModel):
    name: str
    name_en: str
    qty: int
    price_twd: int
    candidates: list[Candidate] = Field(max_length=3)


class ReceiptResponse(BaseModel):
    status: Literal["ok", "unreadable"]
    store: str | None
    total_twd: int | None
    items: list[ReceiptItem] = Field(max_length=20)
    provider: Literal["agy"] = "agy"


class RecognizeResponse(BaseModel):
    status: Literal["ok", "unsure"]
    candidates: list[Candidate] = Field(max_length=3)
    model_version: str


class ModelLabel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    label: str = Field(min_length=1)
    dish_id: int = Field(gt=0)


class ModelMetadata(BaseModel):
    # Evaluation reports may also contain accuracy and confusion-matrix fields.
    threshold: float = Field(default=0.75, ge=0, le=1, allow_inf_nan=False)
    model_version: str = Field(default="bite-vision-unversioned", min_length=1)
