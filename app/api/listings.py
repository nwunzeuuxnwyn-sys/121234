from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.listing import ListingCreate, ListingOut, ListingUpdate
from app.services.listing_service import ListingService

router = APIRouter(tags=["listings"])
service = ListingService()


@router.post("/listings", response_model=ListingOut)
def create_listing(
    payload: ListingCreate,
    db: Session = Depends(get_db),
    host: User = Depends(require_roles(UserRole.HOST, UserRole.ADMIN)),
):
    return service.create_listing(db, host, payload)


@router.patch("/listings/{listing_id}", response_model=ListingOut)
def update_listing(
    listing_id: int,
    payload: ListingUpdate,
    db: Session = Depends(get_db),
    host: User = Depends(require_roles(UserRole.HOST, UserRole.ADMIN)),
):
    return service.update_listing(db, host, listing_id, payload)


@router.get("/listings/search", response_model=list[ListingOut])
def search_listings(
    city: str | None = Query(None),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    db: Session = Depends(get_db),
):
    _ = (start_date, end_date)
    return service.search(db, city)


@router.get("/listings/{listing_id}", response_model=ListingOut)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listings = service.search(db)
    for listing in listings:
        if listing.id == listing_id:
            return listing
    raise HTTPException(status_code=404, detail="Listing not found")
