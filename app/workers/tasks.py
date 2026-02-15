from app.core.crypto import cipher
from app.db.session import SessionLocal
from app.models.booking import AccessCode, Booking, BookingStatus
from app.models.lock import LockIntegration
from app.providers.factory import get_provider
from app.services.booking_service import BookingService
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.generate_access_code_task")
def generate_access_code_task(booking_id: int):
    db = SessionLocal()
    try:
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if not booking or booking.status != BookingStatus.CONFIRMED:
            return {"status": "skipped", "reason": "booking missing or not confirmed"}

        integration = (
            db.query(LockIntegration)
            .filter(LockIntegration.listing_id == booking.listing_id, LockIntegration.is_active.is_(True))
            .first()
        )
        if not integration:
            return {"status": "skipped", "reason": "integration inactive"}

        provider = get_provider(integration.provider)
        start_dt, end_dt = BookingService().booking_window(booking)
        credentials = cipher.decrypt(integration.encrypted_credentials)
        response = provider.create_access_code(credentials, integration.lock_external_id, start_dt, end_dt)

        existing = db.query(AccessCode).filter(AccessCode.booking_id == booking.id).first()
        if existing:
            db.delete(existing)
            db.flush()

        access_code = AccessCode(
            booking_id=booking.id,
            provider=integration.provider,
            code=response["code"],
            external_id=response["external_id"],
            status=response.get("status", "ACTIVE"),
        )
        db.add(access_code)
        db.commit()
        return {"status": "ok", "access_code_id": access_code.id}
    finally:
        db.close()
