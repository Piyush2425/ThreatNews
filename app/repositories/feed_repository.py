from sqlalchemy.orm import Session

from app.models.feed import Feed


class FeedRepository:
    @staticmethod
    def list_feeds(db: Session, include_inactive: bool = True) -> list[Feed]:
        query = db.query(Feed)
        if not include_inactive:
            query = query.filter(Feed.is_active.is_(True))
        return query.order_by(Feed.name.asc()).all()

    @staticmethod
    def get_by_id(db: Session, feed_id: int) -> Feed | None:
        return db.query(Feed).filter(Feed.id == feed_id).first()

    @staticmethod
    def get_by_url(db: Session, url: str) -> Feed | None:
        return db.query(Feed).filter(Feed.url == url).first()

    @staticmethod
    def create(db: Session, data: dict) -> Feed:
        feed = Feed(**data)
        db.add(feed)
        db.commit()
        db.refresh(feed)
        return feed
