from fastapi import FastAPI

from app.api import auth, bookings, listings, locks

app = FastAPI(title="KeyEstate API", version="0.1.0")

app.include_router(auth.router)
app.include_router(listings.router)
app.include_router(locks.router)
app.include_router(bookings.router)


@app.get("/health")
def health():
    return {"status": "ok"}
