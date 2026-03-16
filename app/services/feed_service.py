from datetime import datetime

from sqlalchemy.orm import Session

from app.models.feed import Feed
from app.repositories.feed_repository import FeedRepository


class FeedService:
    @staticmethod
    def list_feeds(db: Session, include_inactive: bool = True) -> list[Feed]:
        return FeedRepository.list_feeds(db, include_inactive=include_inactive)

    @staticmethod
    def create_feed(db: Session, payload: dict) -> Feed:
        existing = FeedRepository.get_by_url(db, payload["url"])
        if existing:
            return existing
        return FeedRepository.create(db, payload)

    @staticmethod
    def mark_check_result(db: Session, feed: Feed, healthy: bool, success: bool):
        feed.last_checked_at = datetime.utcnow()
        feed.healthy = healthy
        if success:
            feed.retry_count = 0
        else:
            feed.retry_count += 1
            feed.failure_count += 1
        db.commit()
        db.refresh(feed)
        return feed
