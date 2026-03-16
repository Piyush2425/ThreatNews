from datetime import datetime

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    env: str


class MessageResponse(BaseModel):
    detail: str


class PaginationParams(BaseModel):
    skip: int = 0
    limit: int = 20


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TimeStamped(BaseModel):
    created_at: datetime
