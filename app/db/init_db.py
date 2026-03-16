from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import engine
from app.ingestion.feed_registry import bootstrap_feeds_from_csv
from app.models import article_tags  # noqa: F401
from app.models import *  # noqa: F403


def init_db(seed_feeds: bool = True) -> None:
    Base.metadata.create_all(bind=engine)

    if seed_feeds:
        db: Session = Session(bind=engine)
        try:
            bootstrap_feeds_from_csv(db)
        finally:
            db.close()
