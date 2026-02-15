from datetime import date

from pydantic import BaseModel

from app.models.booking import BookingStatus


class BookingCreate(BaseModel):
    listing_id: int
    start_date: date
    end_date: date


class BookingOut(BaseModel):
    id: int
    listing_id: int
    guest_id: int
    start_date: date
    end_date: date
    status: BookingStatus

    model_config = {"from_attributes": True}


class BookingDecision(BaseModel):
    approve: bool


class AccessCodeOut(BaseModel):
    provider: str
    code: str
    external_id: str
    status: str
