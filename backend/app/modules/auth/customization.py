"""Private preferences and audience-controlled food identity."""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import text

from app.core.database import get_db
from app.core.security import current_user
from app.modules.auth.models import AccountCustomization
from app.modules.food.interface import matching_catalog
from app.modules.social.interface import active_follow, can_discover, can_view_profile

router = APIRouter(tags=["account-personalization"])
CatalogId = Annotated[int, Field(ge=1, le=2**63 - 1, strict=True)]
STORY_PROMPTS = {
    "comfort": "My comfort meal",
    "ritual": "A little food ritual of mine",
    "adventure": "The dish I would love to try",
    "table": "A good meal always includes",
    "recommendation": "Ask me about",
    "debate": "My most harmless food opinion",
}


class Preferences(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bibi_suggestions: bool = True
    celebrate_matches: bool = True
    reduced_motion: bool = False
    default_post_visibility: Literal["private", "friends", "public"] = "private"
    social_notifications: bool = True
    together_notifications: bool = True


class Story(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    prompt_id: Literal["comfort", "ritual", "adventure", "table", "recommendation", "debate"]
    answer: str = Field(min_length=1, max_length=240)


class FoodProfile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    visibility: Literal["private", "followers", "public"] = "private"
    favorite_dish_ids: list[CatalogId] = Field(default_factory=list, max_length=3)
    want_to_try_shop_ids: list[CatalogId] = Field(default_factory=list, max_length=5)
    invite_line: str = Field(default="", max_length=140)
    stories: list[Story] = Field(default_factory=list, max_length=3)

    @model_validator(mode="after")
    def unique_choices(self):
        if (
            len(set(self.favorite_dish_ids)) != len(self.favorite_dish_ids)
            or len(set(self.want_to_try_shop_ids)) != len(self.want_to_try_shop_ids)
            or len({s.prompt_id for s in self.stories}) != len(self.stories)
        ):
            raise ValueError("Choose each item or story once")
        return self


def preferences_for(db, user_id):
    row = db.get(AccountCustomization, user_id)
    return Preferences.model_validate(row.preferences if row else {}).model_dump()


def own_food_profile(db, user_id):
    row = db.get(AccountCustomization, user_id)
    return FoodProfile.model_validate(row.food_profile if row else {})


def profile_visible(db, viewer, target, profile):
    return viewer == target or (
        can_view_profile(db, viewer, target)
        and (
            profile.visibility == "public"
            or (profile.visibility == "followers" and active_follow(db, viewer, target))
        )
    )


def customization(db, user_id):
    row = db.get(AccountCustomization, user_id)
    if row is None:
        row = AccountCustomization(user_id=user_id, preferences={}, food_profile={})
        db.add(row)
    return row


@router.get("/auth/preferences", response_model=Preferences)
def read_preferences(db=Depends(get_db), user=Depends(current_user)):
    return preferences_for(db, user.id)


@router.put("/auth/preferences", response_model=Preferences)
def save_preferences(data: Preferences, db=Depends(get_db), user=Depends(current_user)):
    db.execute(text("BEGIN IMMEDIATE"))
    customization(db, user.id).preferences = data.model_dump()
    db.commit()
    return data


@router.get("/auth/food-profile", response_model=FoodProfile)
def read_food_profile(db=Depends(get_db), user=Depends(current_user)):
    return own_food_profile(db, user.id)


@router.put("/auth/food-profile", response_model=FoodProfile)
def save_food_profile(data: FoodProfile, db=Depends(get_db), user=Depends(current_user)):
    db.execute(text("BEGIN IMMEDIATE"))
    catalog = matching_catalog(db)
    if not set(data.favorite_dish_ids) <= {d["id"] for d in catalog["dishes"]} or not set(
        data.want_to_try_shop_ids
    ) <= {s["id"] for s in catalog["shops"]}:
        raise HTTPException(422, "Choose available dishes and shops")
    customization(db, user.id).food_profile = data.model_dump()
    db.commit()
    return data


@router.get("/social/people/{identifier}/food-profile", response_model=FoodProfile | None)
def person_food_profile(identifier: uuid.UUID, db=Depends(get_db), user=Depends(current_user)):
    target = str(identifier)
    if not can_discover(db, user.id, target):
        raise HTTPException(404, "Profile unavailable")
    profile = own_food_profile(db, target)
    if not profile_visible(db, user.id, target, profile):
        return None
    return profile.model_dump()


@router.get("/auth/food-story-prompts")
def story_prompts(user=Depends(current_user)):
    return [{"id": key, "text": value} for key, value in STORY_PROMPTS.items()]
