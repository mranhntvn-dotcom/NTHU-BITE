from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


def clean_name(value: str) -> str:
    if not value.strip():
        raise ValueError("Display name cannot be blank")
    return value.strip()


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr = Field(max_length=254)
    password: str = Field(min_length=10, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str):
        return value.lower()


class Registration(Credentials):
    display_name: str = Field(min_length=1, max_length=60)
    _clean_name = field_validator("display_name")(clean_name)


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    display_name: str = Field(min_length=1, max_length=60)
    bio: str = Field(default="", max_length=240)
    _clean_name = field_validator("display_name")(clean_name)


class Profile(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    display_name: str
    bio: str
    created_at: int
    avatar_path: str | None = None


class AvatarInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    image_base64: str = Field(min_length=1, max_length=2_666_668)


class SessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: int
    user: Profile
