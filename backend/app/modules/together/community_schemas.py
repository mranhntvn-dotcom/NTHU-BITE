"""Explicit public response contracts; no ORM or secret-answer serialization."""

from typing import Literal

from pydantic import BaseModel


class PreferencesResponse(BaseModel):
    canteen_ids: list[int]
    shop_ids: list[int]
    dish_ids: list[int]
    tags: list[str]
    dietary: list[str]


class MatchingCardResponse(BaseModel):
    user_id: str
    display_name: str
    age: int
    bio: str
    photo_path: str | None
    preferences: PreferencesResponse


class MatchingProfileResponse(MatchingCardResponse):
    birth_date: str | None
    gender: str
    preferred_gender: str
    min_age: int
    max_age: int


class CatalogItemResponse(BaseModel):
    id: int
    name: str


class ShopResponse(CatalogItemResponse):
    canteen_id: int


class DishResponse(ShopResponse):
    tags: list[str]


class MatchingCatalogResponse(BaseModel):
    canteens: list[CatalogItemResponse]
    shops: list[ShopResponse]
    dishes: list[DishResponse]
    tags: list[str]


class QueueResponse(BaseModel):
    status: Literal["idle", "searching", "expired", "matched"]
    expires_at: int | None = None
    conversation_id: str | None = None
    connection_id: str | None = None
    common: list[str] = []


class MemberResponse(BaseModel):
    user_id: str
    display_name: str
    avatar_path: str | None = None
    role: Literal["owner", "admin", "member"]


class GroupStreakResponse(BaseModel):
    count: int
    state: str
    last_credit_at: int | None


class RequestState(BaseModel):
    status: Literal["pending", "accepted", "declined"]
    from_me: bool


class LastMessage(BaseModel):
    text: str
    kind: str
    mine: bool
    created_at: int


class ConversationResponse(BaseModel):
    id: str
    request: RequestState | None = None
    table_id: str | None = None
    last_read_id: int = 0
    expires_at: int | None = None
    last_message: LastMessage | None = None
    swipe_match_id: str | None = None
    photo_path: str | None = None
    kind: Literal["direct", "group"]
    name: str
    owner_id: str
    members: list[MemberResponse]
    unread: int
    matching_card: MatchingCardResponse | None
    common: list[str]
    connection_status: str
    streak: GroupStreakResponse | None


class MessageResponse(BaseModel):
    id: int
    kind: Literal["text", "dish", "shop", "meal", "bibi", "unavailable"]
    text: str
    sender_id: str | None
    sender_name: str
    reference_id: str | None
    client_key: str | None
    created_at: int


class MessagePageResponse(BaseModel):
    items: list[MessageResponse]
    next_cursor: int | None


class GroupInvitationResponse(BaseModel):
    id: str
    name: str
    inviter_name: str


class ManagedInvitationResponse(BaseModel):
    user_id: str
    display_name: str
    status: str
    expires_at: int


class StatusResponse(BaseModel):
    status: str


class TemplateResponse(BaseModel):
    id: str
    category: Literal["ice", "play", "meal"]
    level: str
    tag: str | None
    text: str


class AnswerResponse(BaseModel):
    user_id: str
    display_name: str
    answer: str
    dish_id: int | None = None
    dish_name: str | None = None


class ActivityResponse(BaseModel):
    id: str
    host: str
    template: TemplateResponse
    status: str
    expires_at: int
    answered: bool
    answered_count: int
    participant_count: int
    answers: list[AnswerResponse]
    turn_user_id: str | None


class AttendanceResponse(BaseModel):
    user_id: str
    display_name: str
    rsvp: str
    confirmed_at: int | None


class CreditResponse(BaseModel):
    scope: str
    attendees: list[str]


class MealResponse(BaseModel):
    id: str
    status: str
    creator_id: str | None = None
    revision: int | None = None
    previous_id: str | None = None
    canteen_id: int | None = None
    canteen_name: str | None = None
    shop_id: int | None = None
    shop_name: str | None = None
    dish_id: int | None = None
    scheduled_at: int | None = None
    timezone: str | None = None
    note: str
    attendees: list[AttendanceResponse]
    credited: list[CreditResponse] = []
