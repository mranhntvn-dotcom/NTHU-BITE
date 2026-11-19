import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, TypeAdapter, field_validator

from app.core.image_policy import MAX_IMAGE_BASE64_CHARS
from app.modules.auth.customization import Preferences

USERNAME_PATTERN = r"[a-z0-9][a-z0-9_.]{2,29}"


def valid_username(value: str) -> bool:
    return re.fullmatch(USERNAME_PATTERN, value, flags=re.ASCII) is not None


def clean_name(value: str) -> str:
    if not value.strip():
        raise ValueError("Display name cannot be blank")
    return value.strip()


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=10, max_length=128)

    @field_validator("username", mode="before")
    @classmethod
    def normalize_username(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("username")
    @classmethod
    def validate_login_identifier(cls, value: str):
        if not valid_username(value):
            # Existing email-based accounts keep their original identifier.
            TypeAdapter(EmailStr).validate_python(value)
        return value


class Registration(Credentials):
    username: str = Field(min_length=3, max_length=30)
    display_name: str | None = Field(default=None, min_length=1, max_length=60)

    @field_validator("username")
    @classmethod
    def validate_new_username(cls, value: str):
        if not valid_username(value):
            raise ValueError(
                "Use 3–30 letters, numbers, dots or underscores; start with a letter or number"
            )
        return value

    @field_validator("display_name")
    @classmethod
    def validate_optional_name(cls, value):
        return clean_name(value) if value is not None else None


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=60)
    bio: str = Field(default="", max_length=240)
    _clean_name = field_validator("display_name")(clean_name)


class Profile(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    username: str
    display_name: str
    bio: str
    created_at: int
    avatar_path: str | None = None
    is_private: bool = False
    preferences: Preferences = Field(default_factory=Preferences)


class AvatarInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    image_base64: str = Field(min_length=1, max_length=MAX_IMAGE_BASE64_CHARS)


class SessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: int
    user: Profile
