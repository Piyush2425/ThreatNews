from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.article import Article
from app.models.enums import ArticleStatus
from app.repositories.article_repository import ArticleRepository


class ArticleService:
    @staticmethod
    def create_article(db: Session, payload: dict):
        published_at = payload.get("published_at") or datetime.utcnow()
        data = {
            **payload,
            "published_at": published_at,
            "dedupe_hash": Article.build_dedupe_hash(payload.get("title", ""), payload.get("source_url", ""), published_at),
        }
        return ArticleRepository.create_or_none_if_duplicate(db, data)

    @staticmethod
    def list_articles(db: Session, include_archived: bool, skip: int, limit: int):
        return ArticleRepository.list_articles(db, include_archived=include_archived, skip=skip, limit=limit)

    @staticmethod
    def update_status(db: Session, article_id: int, status: ArticleStatus):
        article = ArticleRepository.get_by_id(db, article_id)
        if not article:
            return None
        article.status = status
        article.archived_at = datetime.utcnow() if status == ArticleStatus.archived else None
        db.commit()
        db.refresh(article)
        return article

    @staticmethod
    def run_archive_job(db: Session) -> int:
        settings = get_settings()
        older_than = datetime.utcnow() - timedelta(days=settings.ARCHIVE_AFTER_DAYS)
        return ArticleRepository.archive_old_articles(db, older_than)
