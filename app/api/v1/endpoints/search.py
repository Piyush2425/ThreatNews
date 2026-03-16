from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.search import SearchResponse
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.get("", response_model=SearchResponse)
def search_news(
    q: str = Query(..., min_length=1, max_length=200),
    include_archived: bool = Query(True),
    category: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
):
    total, items = SearchService.search(db, q, include_archived, category, severity, skip, limit)
    return SearchResponse(total=total, items=items)
