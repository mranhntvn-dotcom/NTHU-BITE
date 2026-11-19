from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.core.image_policy import MAX_IMAGE_BASE64_CHARS


class InvitationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr | None = Field(default=None, max_length=254)
    friend_id: UUID | None = None
    canteen_id: int = Field(gt=0, le=2**63 - 1, strict=True)

    @model_validator(mode="after")
    def one_partner(self):
        if (self.email is None) == (self.friend_id is None):
            raise ValueError("Provide either email or friend_id")
        return self


class LocationInput(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy: float = Field(ge=0, le=50)


class ConfirmationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    method: Literal["manual", "gps", "test"]
    location: LocationInput | None = None
    recover: bool = Field(default=False, strict=True)

    @model_validator(mode="after")
    def consistent_location(self):
        if (self.method == "gps") != (self.location is not None):
            raise ValueError("GPS requires a location; manual confirmation must omit location")
        return self


class SessionResponse(BaseModel):
    id: str
    inviter_id: str
    invitee_id: str
    partner_name: str
    status: Literal["invited", "accepted", "completed", "cancelled"]
    created_at: int
    completed_at: int | None
    inviter_confirmed: bool
    invitee_confirmed: bool
    verification: Literal["manual", "gps", "test"] | None
    recovery_requested: bool
    credited: bool
    recovered: bool
    friendship_active: bool
    policy_version: int
    confirmation_mode: Literal["gps", "test"]
    canteen_id: int | None
    canteen_name: str | None
    venue_version: int
    venue_locked: bool
    gps_ready: bool
    gps_expires_at: int | None
    photos: list["MealPhotoResponse"]
    shops: list["MealShopResponse"]
    venue_change: "VenueChangeResponse | None"


class MealPhotoResponse(BaseModel):
    id: str
    owner_id: str
    author_name: str
    image_path: str
    created_at: int


class MealShopResponse(BaseModel):
    user_id: str
    shop_id: int
    shop_name: str


class VenueChangeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    canteen_id: int = Field(gt=0, le=2**63 - 1, strict=True)
    venue_version: int = Field(gt=0, le=2**63 - 1, strict=True)


class VenueChangeResponse(BaseModel):
    id: str
    requester_id: str
    canteen_id: int
    canteen_name: str
    venue_version: int


class ShopChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    shop_id: int = Field(gt=0, le=2**63 - 1, strict=True)


class MealPhotoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    capture_ticket: UUID
    image_base64: str = Field(min_length=4, max_length=MAX_IMAGE_BASE64_CHARS)


class StreakResponse(BaseModel):
    partner_id: str
    partner_name: str
    count: int
    last_credit_at: int | None
    state: Literal["active", "recoverable", "expired"]
    recovery_uses_remaining: int


class MemoryInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    caption: str = Field(default="", max_length=1000)
    image_base64: str = Field(min_length=4, max_length=MAX_IMAGE_BASE64_CHARS)


class MemoryResponse(BaseModel):
    id: str
    session_id: str
    contributor_name: str
    caption: str
    created_at: int
    image_path: str
