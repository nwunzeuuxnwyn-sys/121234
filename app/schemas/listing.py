from datetime import time

from pydantic import BaseModel, Field

from app.models.listing import KeyMode


class ListingCreate(BaseModel):
    title: str
    description: str
    city: str
    address: str
    price_per_night: int = Field(gt=0)
    key_mode: KeyMode
    meet_instructions: str | None = None
    check_in_time: time
    check_out_time: time
    photo_urls: list[str] = []


class ListingUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    city: str | None = None
    address: str | None = None
    price_per_night: int | None = Field(default=None, gt=0)
    key_mode: KeyMode | None = None
    meet_instructions: str | None = None
    check_in_time: time | None = None
    check_out_time: time | None = None
    is_published: bool | None = None
    photo_urls: list[str] | None = None


class ListingPhotoOut(BaseModel):
    id: int
    url: str

    model_config = {"from_attributes": True}


class ListingOut(BaseModel):
    id: int
    host_id: int
    title: str
    description: str
    city: str
    address: str
    price_per_night: int
    is_published: bool
    key_mode: KeyMode
    meet_instructions: str | None
    check_in_time: time
    check_out_time: time
    photos: list[ListingPhotoOut]

    model_config = {"from_attributes": True}
