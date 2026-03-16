from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.tracking import TrackVisitRequest, UserHistoryResponse
from app.services.tracking_service import TrackingService

router = APIRouter(prefix="/history", tags=["history"])


@router.post("/visit", response_model=UserHistoryResponse, status_code=201)
def track_visit(
    payload: TrackVisitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TrackingService.track_visit(db, current_user.id, payload.article_id, payload.category_clicked)


@router.get("", response_model=list[UserHistoryResponse])
def get_my_history(
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TrackingService.get_history(db, current_user.id, limit=limit)
