"""Explicit local catalog configuration. Coordinates must have a supplied source."""

import argparse
import json
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select

from app.core.database import SessionLocal, get_db
from app.core.security import current_user
from app.modules.food.hours import shop_info, status
from app.modules.food.hours import validate as validate_hours
from app.modules.food.import_catalog import validate_catalog
from app.modules.food.interface import venue
from app.modules.food.models import Canteen, CanteenLocation, Shop
from app.modules.food.schemas import ShopResponse

router = APIRouter(prefix="/food", tags=["food"])


@router.get("/shops", response_model=list[ShopResponse])
def shops(
    canteen_id: int = Query(gt=0, le=2**63 - 1), db=Depends(get_db), user=Depends(current_user)
):
    venue(db, canteen_id)
    rows = db.scalars(select(Shop).where(Shop.canteen_id == canteen_id).order_by(Shop.id))
    return [ShopResponse.model_validate(row).model_copy(update=status(shop_info(row.id)))
            for row in rows]


class LocationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    canteen_id: int = Field(gt=0, le=2**63 - 1, strict=True)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    radius_m: int = Field(ge=30, le=300, strict=True)
    source: str = Field(min_length=1, max_length=500)


class ShopConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: int = Field(gt=0, le=2**63 - 1, strict=True)
    canteen_id: int = Field(gt=0, le=2**63 - 1, strict=True)
    name: str = Field(min_length=1, max_length=100)
    source: str = Field(min_length=1, max_length=500)
    is_demo: bool = Field(strict=True)
    # Read at request time from this file by hours.py; never stored in the database.
    floor: str | None = None
    hours: dict[str, str] | None = None
    closed_dates: list[dict[str, str]] | None = None
    hours_note: str | None = Field(default=None, max_length=300)

    @model_validator(mode="after")
    def valid_hours(self):
        validate_hours(self.model_dump())
        return self


SHOP_COLUMNS = {"id", "canteen_id", "name", "source", "is_demo"}


class VenueConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")
    locations: list[LocationConfig] = Field(max_length=100)
    shops: list[ShopConfig] = Field(max_length=1000)
    canteens: list[dict] = Field(default_factory=list, max_length=100)
    hours_source: str | None = Field(default=None, max_length=500)


def configure(db, data: VenueConfig):
    validate_catalog({"canteens": data.canteens, "dishes": []})
    for item in data.canteens:
        old = db.get(Canteen, item["id"])
        if old is None:
            db.add(Canteen(**item))
        elif any(getattr(old, key) != value for key, value in item.items()):
            raise ValueError(
                "Canteen ID already belongs to different catalog data; nothing changed"
            )
    db.flush()
    if len({v.canteen_id for v in data.locations}) != len(data.locations):
        raise ValueError("Duplicate canteen GPS configuration")
    if len({v.id for v in data.shops}) != len(data.shops):
        raise ValueError("Duplicate shop ID")
    for item in data.locations:
        venue(db, item.canteen_id)
        if not item.source.strip():
            raise ValueError("A coordinate source is required")
        row = db.get(CanteenLocation, item.canteen_id)
        if row is None:
            db.add(CanteenLocation(**item.model_dump()))
        else:
            for key, value in item.model_dump().items():
                setattr(row, key, value)
    for item in data.shops:
        parent = venue(db, item.canteen_id)
        if (
            not item.name.strip()
            or not item.source.strip()
            or (parent.is_demo and not item.is_demo)
            or (item.is_demo and not item.name.startswith("[DEMO] "))
        ):
            raise ValueError("Supply a named, sourced shop with honest DEMO labeling")
        old = db.get(Shop, item.id)
        if old and old.canteen_id != item.canteen_id:
            raise ValueError("Do not move an existing shop to another canteen")
        if old:
            old.name, old.source = item.name.strip(), item.source.strip()
        else:
            db.add(Shop(**item.model_dump(include=SHOP_COLUMNS)))
    db.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    data = VenueConfig.model_validate(json.loads(args.file.read_text(encoding="utf-8")))
    with SessionLocal() as db:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")
        configure(db, data)
        db.commit()
    print("GPS areas and shops configured. Existing meal venue snapshots are unchanged.")


if __name__ == "__main__":
    main()
