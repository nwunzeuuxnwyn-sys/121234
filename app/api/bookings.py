from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.booking import AccessCodeOut, BookingCreate, BookingDecision, BookingOut
from app.services.booking_service import BookingService

router = APIRouter(tags=["bookings"])
service = BookingService()


@router.post("/bookings", response_model=BookingOut)
def create_booking(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    guest: User = Depends(require_roles(UserRole.GUEST, UserRole.HOST, UserRole.ADMIN)),
):
    return service.create_booking(db, guest, payload.listing_id, payload.start_date, payload.end_date)


@router.post("/host/bookings/{booking_id}/decision", response_model=BookingOut)
def host_decision(
    booking_id: int,
    payload: BookingDecision,
    db: Session = Depends(get_db),
    host: User = Depends(require_roles(UserRole.HOST, UserRole.ADMIN)),
):
    return service.host_decide(db, host, booking_id, payload.approve)


@router.get("/bookings/{booking_id}/access-code", response_model=AccessCodeOut)
def get_booking_access_code(
    booking_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return service.get_access_code(db, booking_id, user)
