from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ArticleStatus


class ArticleBase(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str | None = None
    summary: str | None = None
    category: str = Field(min_length=1, max_length=120)
    severity: str = Field(min_length=1, max_length=50)
    source_name: str = Field(min_length=1, max_length=255)
    source_url: str = Field(min_length=1, max_length=1000)
    image_url: str | None = None
    published_at: datetime | None = None
    feed_id: int | None = None


class ArticleCreate(ArticleBase):
    pass


class ArticleResponse(ArticleBase):
    id: int
    status: ArticleStatus
    archived_at: datetime | None
    dedupe_hash: str
    created_at: datetime

    class Config:
        from_attributes = True


class ArticleStatusUpdate(BaseModel):
    status: ArticleStatus
