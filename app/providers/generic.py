import random
import uuid
from datetime import datetime

from app.providers.base import LockProvider


class GenericLockProvider(LockProvider):
    def validate_credentials(self, credentials: str) -> tuple[bool, str]:
        if credentials and len(credentials.strip()) >= 6:
            return True, "Credentials are valid"
        return False, "Credentials must be at least 6 characters"

    def list_locks(self, credentials: str) -> list[dict]:
        return [
            {"external_id": "lock-001", "name": "Main Entrance"},
            {"external_id": "lock-002", "name": "Back Door"},
        ]

    def create_access_code(self, credentials: str, lock_external_id: str, start_at: datetime, end_at: datetime) -> dict:
        code = f"{random.randint(0, 999999):06d}"
        return {
            "code": code,
            "external_id": str(uuid.uuid4()),
            "status": "ACTIVE",
            "valid_from": start_at.isoformat(),
            "valid_to": end_at.isoformat(),
            "lock_external_id": lock_external_id,
        }

    def revoke_access_code(self, credentials: str, external_code_id: str) -> bool:
        return True

    def get_access_code_status(self, credentials: str, external_code_id: str) -> str:
        return "ACTIVE"
