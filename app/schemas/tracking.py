from datetime import datetime

from pydantic import BaseModel, Field


class TrackVisitRequest(BaseModel):
    article_id: int
    category_clicked: str | None = Field(default=None, max_length=120)


class UserHistoryResponse(BaseModel):
    id: int
    article_id: int
    category_clicked: str | None
    visited_at: datetime

    class Config:
        from_attributes = True


class UserPreferenceResponse(BaseModel):
    topic: str
    score: float
    updated_at: datetime

    class Config:
        from_attributes = True
