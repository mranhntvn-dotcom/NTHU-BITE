from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Audience = Literal["private", "friends", "public"]


class AudienceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    visibility: Audience


class PhotoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    caption: str = Field(default="", max_length=1000)
    image_base64: str = Field(min_length=4, max_length=2_700_000)


class PostInput(PhotoInput):
    visibility: Audience = "private"
    dish_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    canteen_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)


class PostResponse(BaseModel):
    id: str
    caption: str
    created_at: int
    dish_id: int | None
    canteen_id: int | None
    visibility: Audience
    owner_id: str
    author_name: str
    following_author: bool
    image_path: str
