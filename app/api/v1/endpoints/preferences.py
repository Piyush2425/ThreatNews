from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.tracking import UserPreferenceResponse
from app.services.tracking_service import TrackingService

router = APIRouter(prefix="/preferences", tags=["preferences"])


@router.get("", response_model=list[UserPreferenceResponse])
def get_my_preferences(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TrackingService.get_preferences(db, current_user.id, limit=limit)
