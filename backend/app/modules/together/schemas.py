from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class InvitationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr | None = Field(default=None, max_length=254)
    friend_id: UUID | None = None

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
    method: Literal["manual", "gps"]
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
    verification: Literal["manual", "gps"] | None
    recovery_requested: bool
    credited: bool
    recovered: bool
    friendship_active: bool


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
    image_base64: str = Field(min_length=4, max_length=2_700_000)


class MemoryResponse(BaseModel):
    id: str
    session_id: str
    contributor_name: str
    caption: str
    created_at: int
    image_path: str
