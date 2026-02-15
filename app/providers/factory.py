from fastapi import HTTPException

from app.providers.base import LockProvider
from app.providers.generic import GenericLockProvider


PROVIDERS: dict[str, LockProvider] = {
    "GENERIC": GenericLockProvider(),
}


def get_provider(provider: str) -> LockProvider:
    normalized = provider.upper()
    if normalized not in PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unsupported provider: {provider}")
    return PROVIDERS[normalized]
