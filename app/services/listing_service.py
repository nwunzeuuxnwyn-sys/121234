from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.listing import Listing, ListingPhoto
from app.models.user import User
from app.schemas.listing import ListingCreate, ListingUpdate


class ListingService:
    def create_listing(self, db: Session, host: User, payload: ListingCreate) -> Listing:
        if payload.key_mode.value == "MEET" and not payload.meet_instructions:
            raise HTTPException(status_code=400, detail="meet_instructions is required for MEET mode")

        listing = Listing(
            host_id=host.id,
            title=payload.title,
            description=payload.description,
            city=payload.city,
            address=payload.address,
            price_per_night=payload.price_per_night,
            key_mode=payload.key_mode,
            meet_instructions=payload.meet_instructions,
            check_in_time=payload.check_in_time,
            check_out_time=payload.check_out_time,
        )
        db.add(listing)
        db.flush()

        for url in payload.photo_urls:
            db.add(ListingPhoto(listing_id=listing.id, url=url))

        db.commit()
        db.refresh(listing)
        return listing

    def update_listing(self, db: Session, host: User, listing_id: int, payload: ListingUpdate) -> Listing:
        listing = db.query(Listing).filter(Listing.id == listing_id).first()
        if not listing:
            raise HTTPException(status_code=404, detail="Listing not found")
        if listing.host_id != host.id and host.role.value != "ADMIN":
            raise HTTPException(status_code=403, detail="No permission")

        for field, value in payload.model_dump(exclude_unset=True).items():
            if field == "photo_urls":
                continue
            setattr(listing, field, value)

        if payload.photo_urls is not None:
            listing.photos.clear()
            for url in payload.photo_urls:
                listing.photos.append(ListingPhoto(url=url))

        if listing.key_mode == "MEET" and not listing.meet_instructions:
            raise HTTPException(status_code=400, detail="meet_instructions is required for MEET mode")

        db.commit()
        db.refresh(listing)
        return listing

    def search(self, db: Session, city: str | None = None) -> list[Listing]:
        q = db.query(Listing).filter(Listing.is_published.is_(True))
        if city:
            q = q.filter(Listing.city.ilike(f"%{city}%"))
        return q.all()
