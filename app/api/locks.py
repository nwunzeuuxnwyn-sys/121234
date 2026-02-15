from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.lock import LockConnectRequest, LockOut, LockValidateRequest, LockValidateResponse
from app.services.lock_service import LockService

router = APIRouter(prefix="/locks", tags=["locks"])
service = LockService()


@router.post("/validate", response_model=LockValidateResponse)
def validate_lock(payload: LockValidateRequest):
    valid, message = service.validate(payload)
    return LockValidateResponse(valid=valid, message=message)


@router.get("/list", response_model=list[LockOut])
def list_locks(provider: str = Query(...), credentials: str = Query(...)):
    data = service.list_locks(provider, credentials)
    return [LockOut(**item) for item in data]


@router.post("/connect/{listing_id}")
def connect_lock(
    listing_id: int,
    payload: LockConnectRequest,
    db: Session = Depends(get_db),
    host: User = Depends(require_roles(UserRole.HOST, UserRole.ADMIN)),
):
    return service.connect_lock(db, host, listing_id, payload)
