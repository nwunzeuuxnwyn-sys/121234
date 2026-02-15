from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.models.booking import AccessCode, Booking, BookingStatus
from app.models.listing import KeyMode, Listing
from app.models.lock import LockIntegration
from app.models.user import User
from app.workers.tasks import generate_access_code_task


class BookingService:
    def create_booking(self, db: Session, guest: User, listing_id: int, start_date, end_date) -> Booking:
        listing = db.query(Listing).filter(Listing.id == listing_id, Listing.is_published.is_(True)).first()
        if not listing:
            raise HTTPException(status_code=404, detail="Listing not found")
        if start_date >= end_date:
            raise HTTPException(status_code=400, detail="Invalid date range")

        overlap = (
            db.query(Booking)
            .filter(
                Booking.listing_id == listing_id,
                Booking.status == BookingStatus.CONFIRMED,
                and_(Booking.start_date < end_date, Booking.end_date > start_date),
            )
            .first()
        )
        if overlap:
            raise HTTPException(status_code=400, detail="Dates overlap with confirmed booking")

        booking = Booking(listing_id=listing_id, guest_id=guest.id, start_date=start_date, end_date=end_date, status=BookingStatus.PENDING)
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking

    def host_decide(self, db: Session, host: User, booking_id: int, approve: bool) -> Booking:
        booking = db.query(Booking).join(Listing).filter(Booking.id == booking_id).first()
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        listing = booking.listing
        if listing.host_id != host.id and host.role.value != "ADMIN":
            raise HTTPException(status_code=403, detail="No permission")
        if booking.status != BookingStatus.PENDING:
            raise HTTPException(status_code=400, detail="Booking is not pending")

        if approve:
            overlap = (
                db.query(Booking)
                .filter(
                    Booking.id != booking.id,
                    Booking.listing_id == booking.listing_id,
                    Booking.status == BookingStatus.CONFIRMED,
                    and_(Booking.start_date < booking.end_date, Booking.end_date > booking.start_date),
                )
                .first()
            )
            if overlap:
                raise HTTPException(status_code=409, detail="Cannot confirm because of overlap")
            booking.status = BookingStatus.CONFIRMED
        else:
            booking.status = BookingStatus.CANCELLED

        db.commit()
        db.refresh(booking)

        if approve and listing.key_mode == KeyMode.REMOTE:
            integration = db.query(LockIntegration).filter(LockIntegration.listing_id == listing.id, LockIntegration.is_active.is_(True)).first()
            if integration:
                generate_access_code_task.delay(booking.id)

        return booking

    def get_access_code(self, db: Session, booking_id: int, user: User) -> AccessCode:
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")
        listing = booking.listing
        allowed = user.role.value == "ADMIN" or user.id in (booking.guest_id, listing.host_id)
        if not allowed:
            raise HTTPException(status_code=403, detail="No permission")

        code = db.query(AccessCode).filter(AccessCode.booking_id == booking_id).first()
        if not code:
            raise HTTPException(status_code=404, detail="Access code is not ready")
        return code

    def booking_window(self, booking: Booking) -> tuple[datetime, datetime]:
        start_dt = datetime.combine(booking.start_date, booking.listing.check_in_time)
        end_dt = datetime.combine(booking.end_date, booking.listing.check_out_time)
        return start_dt, end_dt
