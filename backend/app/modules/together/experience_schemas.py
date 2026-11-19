"""Explicit response contracts for consent-filtered product experiences."""

from typing import Literal

from pydantic import BaseModel


class MatchMomentResponse(BaseModel):
    show: bool


class SharedStoryResponse(BaseModel):
    id: int


class TicketAttendeeResponse(BaseModel):
    user_id: str
    display_name: str


class MealTicketResponse(BaseModel):
    id: str
    place: str
    dish: str | None
    scheduled_at: int
    timezone: str
    attendees: list[TicketAttendeeResponse]
    public: bool
    own_consent: bool
    can_manage: bool
    consent_count: int


class MealTicketPageResponse(BaseModel):
    items: list[MealTicketResponse]
    next_offset: int | None


class TableItemResponse(BaseModel):
    id: int
    name: str
    canteen_id: int


class TableSuggestionResponse(BaseModel):
    id: str
    kind: Literal["dish", "shop"]
    item: TableItemResponse | None
    note: str
    proposer: str
    votes: int
    voted: bool
    can_remove: bool


class GroupTableResponse(BaseModel):
    description: str
    signature_dish_id: int | None
    suggestions: list[TableSuggestionResponse]
