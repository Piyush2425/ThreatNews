from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.services.article_service import ArticleService
from app.services.feed_service import FeedService
from app.services.scraper_status_service import ScraperStatusService
from app.workers.ingestion_worker import run_feed_ingestion

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/archive-old")
def archive_old_articles(db: Session = Depends(get_db), _: object = Depends(get_current_admin)):
    count = ArticleService.run_archive_job(db)
    return {"archived": count}


@router.post("/ingestion/run")
def run_ingestion(db: Session = Depends(get_db), _: object = Depends(get_current_admin)):
    feeds = FeedService.list_feeds(db, include_inactive=False)
    result = run_feed_ingestion(db, feeds)
    return {"feeds": len(feeds), **result}


@router.get("/scraper-status")
def scraper_status(db: Session = Depends(get_db), _: object = Depends(get_current_admin)):
    return ScraperStatusService.get_scraper_status(db)
