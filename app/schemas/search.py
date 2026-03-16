from pydantic import BaseModel

from app.schemas.article import ArticleResponse


class SearchResponse(BaseModel):
    total: int
    items: list[ArticleResponse]
