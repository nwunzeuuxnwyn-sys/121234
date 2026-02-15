from pydantic import BaseModel


class LockConnectRequest(BaseModel):
    provider: str
    credentials: str
    lock_external_id: str


class LockValidateRequest(BaseModel):
    provider: str
    credentials: str


class LockValidateResponse(BaseModel):
    valid: bool
    message: str


class LockOut(BaseModel):
    external_id: str
    name: str
