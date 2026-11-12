from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.image_policy import MAX_IMAGE_BASE64_CHARS

Audience = Literal["private", "friends", "public"]
Verdict = Literal["worth_it", "okay", "skip"]


class AudienceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    visibility: Audience


class PhotoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    caption: str = Field(default="", max_length=1000)
    image_base64: str = Field(min_length=4, max_length=MAX_IMAGE_BASE64_CHARS)


class PostInput(PhotoInput):
    purpose: Literal["blog", "question", "poll"]
    image_base64: str | None = Field(default=None, min_length=4, max_length=MAX_IMAGE_BASE64_CHARS)
    capture_ticket: str | None = Field(default=None, min_length=36, max_length=36)
    poll_options: list[str] = Field(default_factory=list, max_length=4)
    visibility: Audience = "private"
    dish_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    canteen_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    shop_id: int | None = Field(default=None, ge=1, le=2**63 - 1, strict=True)
    verdict: Verdict | None = None
    photo_source: Literal["camera", "upload"] = "camera"

    @model_validator(mode="after")
    def content(self):
        self.caption = self.caption.strip()
        if not self.caption:
            raise ValueError("Write your question or meal story")
        if self.purpose == "blog" and not self.image_base64:
            raise ValueError("A meal blog needs a photo")
        if self.photo_source == "upload":
            if not self.image_base64 or self.capture_ticket:
                raise ValueError("An uploaded post needs one photo and no camera ticket")
        elif bool(self.image_base64) != bool(self.capture_ticket):
            raise ValueError("Photos require an in-app camera ticket")
        options = [value.strip() for value in self.poll_options]
        if self.purpose == "poll":
            if (self.image_base64 or not 2 <= len(options) <= 4
                    or any(not v or len(v) > 100 for v in options)
                    or len({v.casefold() for v in options}) != len(options)):
                raise ValueError("Polls need 2–4 distinct text options and no photo")
        elif options:
            raise ValueError("Only polls have options")
        if self.shop_id is not None and self.canteen_id is None:
            raise ValueError("Select a canteen before a shop")
        if self.verdict is not None and self.dish_id is None and self.canteen_id is None:
            raise ValueError("A verdict needs a dish or canteen")
        self.poll_options = options
        return self


class PollOptionResponse(BaseModel):
    id: str
    label: str
    votes: int | None


class PollResponse(BaseModel):
    options: list[PollOptionResponse]
    selected_id: str | None
    total_votes: int | None


class VoteInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    option_id: str = Field(min_length=36, max_length=36)


class CommentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=1000)

    @field_validator("text")
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError("Write a comment")
        return value.strip()


class CommentResponse(BaseModel):
    id: str
    owner_id: str
    author_name: str
    author_avatar_path: str | None = None
    text: str
    created_at: int


class PostResponse(BaseModel):
    id: str
    caption: str
    created_at: int
    dish_id: int | None
    canteen_id: int | None
    visibility: Audience
    owner_id: str
    author_name: str
    author_avatar_path: str | None = None
    following_author: bool
    image_path: str | None
    purpose: Literal["legacy", "blog", "question", "poll"]
    shop_id: int | None
    canteen_name: str | None
    shop_name: str | None
    liked: bool
    likes_count: int
    comments_count: int
    poll: PollResponse | None
    verdict: Verdict | None = None
    dish_name: str | None = None
    dish_price_twd: int | None = None
    photo_source: Literal["camera", "upload"] | None = None


class FeedPage(BaseModel):
    items: list[PostResponse]
    next_cursor: str | None


class FeedPulse(BaseModel):
    count: int
