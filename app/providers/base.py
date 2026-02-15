from abc import ABC, abstractmethod
from datetime import datetime


class LockProvider(ABC):
    @abstractmethod
    def validate_credentials(self, credentials: str) -> tuple[bool, str]:
        pass

    @abstractmethod
    def list_locks(self, credentials: str) -> list[dict]:
        pass

    @abstractmethod
    def create_access_code(self, credentials: str, lock_external_id: str, start_at: datetime, end_at: datetime) -> dict:
        pass

    @abstractmethod
    def revoke_access_code(self, credentials: str, external_code_id: str) -> bool:
        pass

    @abstractmethod
    def get_access_code_status(self, credentials: str, external_code_id: str) -> str:
        pass
