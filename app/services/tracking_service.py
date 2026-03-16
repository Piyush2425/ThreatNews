from datetime import datetime

from sqlalchemy.orm import Session

from app.models.user_tracking import UserHistory, UserPreference


class TrackingService:
    @staticmethod
    def track_visit(db: Session, user_id: int, article_id: int, category_clicked: str | None):
        history = UserHistory(user_id=user_id, article_id=article_id, category_clicked=category_clicked)
        db.add(history)

        topic = category_clicked.strip().lower() if category_clicked else None
        if topic:
            pref = db.query(UserPreference).filter(
                UserPreference.user_id == user_id,
                UserPreference.topic == topic,
            ).first()
            if pref:
                pref.score += 1.0
                pref.updated_at = datetime.utcnow()
            else:
                db.add(UserPreference(user_id=user_id, topic=topic, score=1.0))

        db.commit()
        db.refresh(history)
        return history

    @staticmethod
    def get_history(db: Session, user_id: int, limit: int = 100):
        return db.query(UserHistory).filter(UserHistory.user_id == user_id).order_by(UserHistory.visited_at.desc()).limit(limit).all()

    @staticmethod
    def get_preferences(db: Session, user_id: int, limit: int = 20):
        return (
            db.query(UserPreference)
            .filter(UserPreference.user_id == user_id)
            .order_by(UserPreference.score.desc(), UserPreference.updated_at.desc())
            .limit(limit)
            .all()
        )
