from datetime import datetime

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.article import Article
from app.models.enums import ArticleStatus


class ArticleRepository:
    @staticmethod
    def get_by_id(db: Session, article_id: int) -> Article | None:
        return db.query(Article).filter(Article.id == article_id).first()

    @staticmethod
    def list_articles(db: Session, include_archived: bool = False, skip: int = 0, limit: int = 20) -> list[Article]:
        query = db.query(Article)
        if not include_archived:
            query = query.filter(Article.status == ArticleStatus.active)
        return query.order_by(Article.published_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def create_or_none_if_duplicate(db: Session, data: dict) -> Article | None:
        existing = db.query(Article).filter(
            or_(Article.source_url == data["source_url"], Article.dedupe_hash == data["dedupe_hash"])
        ).first()
        if existing:
            return None
        article = Article(**data)
        db.add(article)
        db.commit()
        db.refresh(article)
        return article

    @staticmethod
    def search(
        db: Session,
        query_text: str,
        include_archived: bool,
        category: str | None,
        severity: str | None,
        skip: int,
        limit: int,
    ) -> tuple[int, list[Article]]:
        term = f"%{query_text}%"
        query = db.query(Article).filter(
            or_(
                Article.title.ilike(term),
                Article.description.ilike(term),
                Article.summary.ilike(term),
                Article.source_name.ilike(term),
                Article.category.ilike(term),
            )
        )

        if not include_archived:
            query = query.filter(Article.status == ArticleStatus.active)
        if category:
            query = query.filter(func.lower(Article.category) == category.lower())
        if severity:
            query = query.filter(func.lower(Article.severity) == severity.lower())

        total = query.count()
        items = query.order_by(Article.published_at.desc()).offset(skip).limit(limit).all()
        return total, items

    @staticmethod
    def archive_old_articles(db: Session, older_than: datetime) -> int:
        updated = db.query(Article).filter(
            Article.status == ArticleStatus.active,
            Article.published_at < older_than,
        ).update({"status": ArticleStatus.archived, "archived_at": datetime.utcnow()}, synchronize_session=False)
        db.commit()
        return updated
