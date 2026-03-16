from datetime import datetime

from pydantic import BaseModel, HttpUrl, Field


class FeedBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    url: HttpUrl
    category: str = Field(min_length=1, max_length=120)
    source_type: str = "rss"
    source_metadata: str | None = None
    is_active: bool = True
    schedule_cron: str | None = None


class FeedCreate(FeedBase):
    pass


class FeedUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    category: str | None = Field(default=None, min_length=1, max_length=120)
    source_metadata: str | None = None
    is_active: bool | None = None
    schedule_cron: str | None = None


class FeedResponse(FeedBase):
    id: int
    healthy: bool
    retry_count: int
    failure_count: int
    last_checked_at: datetime | None
    created_at: datetime

    class Config:
        from_attributes = True
