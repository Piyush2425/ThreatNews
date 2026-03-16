from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.schemas.feed import FeedCreate, FeedResponse
from app.services.feed_service import FeedService

router = APIRouter(prefix="/feeds", tags=["feeds"])


@router.get("", response_model=list[FeedResponse])
def list_feeds(
    include_inactive: bool = Query(True),
    db: Session = Depends(get_db),
):
    return FeedService.list_feeds(db, include_inactive=include_inactive)


@router.post("", response_model=FeedResponse, status_code=201)
def create_feed(
    payload: FeedCreate,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    return FeedService.create_feed(db, payload.model_dump())
