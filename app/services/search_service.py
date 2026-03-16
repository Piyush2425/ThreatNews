from sqlalchemy.orm import Session

from app.repositories.article_repository import ArticleRepository


class SearchService:
    @staticmethod
    def search(
        db: Session,
        query_text: str,
        include_archived: bool,
        category: str | None,
        severity: str | None,
        skip: int,
        limit: int,
    ):
        return ArticleRepository.search(db, query_text, include_archived, category, severity, skip, limit)
