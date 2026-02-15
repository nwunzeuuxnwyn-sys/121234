from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.crypto import cipher
from app.models.listing import Listing
from app.models.lock import LockIntegration
from app.models.user import User
from app.providers.factory import get_provider
from app.schemas.lock import LockConnectRequest, LockValidateRequest


class LockService:
    def validate(self, payload: LockValidateRequest) -> tuple[bool, str]:
        provider = get_provider(payload.provider)
        return provider.validate_credentials(payload.credentials)

    def list_locks(self, provider_name: str, credentials: str) -> list[dict]:
        provider = get_provider(provider_name)
        ok, msg = provider.validate_credentials(credentials)
        if not ok:
            raise HTTPException(status_code=400, detail=msg)
        return provider.list_locks(credentials)

    def connect_lock(self, db: Session, host: User, listing_id: int, payload: LockConnectRequest) -> LockIntegration:
        listing = db.query(Listing).filter(Listing.id == listing_id).first()
        if not listing:
            raise HTTPException(status_code=404, detail="Listing not found")
        if listing.host_id != host.id and host.role.value != "ADMIN":
            raise HTTPException(status_code=403, detail="No permission")

        provider = get_provider(payload.provider)
        ok, msg = provider.validate_credentials(payload.credentials)
        if not ok:
            raise HTTPException(status_code=400, detail=msg)

        integration = db.query(LockIntegration).filter(LockIntegration.listing_id == listing.id).first()
        if integration is None:
            integration = LockIntegration(listing_id=listing.id, provider=payload.provider.upper(), encrypted_credentials="", lock_external_id=payload.lock_external_id)
            db.add(integration)

        integration.provider = payload.provider.upper()
        integration.encrypted_credentials = cipher.encrypt(payload.credentials)
        integration.lock_external_id = payload.lock_external_id
        integration.is_active = True

        db.commit()
        db.refresh(integration)
        return integration
