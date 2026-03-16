from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.schemas.article import ArticleCreate, ArticleResponse, ArticleStatusUpdate
from app.services.article_service import ArticleService

router = APIRouter(prefix="/news", tags=["news"])


@router.get("", response_model=list[ArticleResponse])
def list_news(
    include_archived: bool = Query(False),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return ArticleService.list_articles(db, include_archived=include_archived, skip=skip, limit=limit)


@router.post("", response_model=ArticleResponse, status_code=201)
def create_news(payload: ArticleCreate, db: Session = Depends(get_db), _: object = Depends(get_current_admin)):
    article = ArticleService.create_article(db, payload.model_dump())
    if article is None:
        raise HTTPException(status_code=409, detail="Duplicate article")
    return article


@router.patch("/{article_id}/status", response_model=ArticleResponse)
def update_news_status(
    article_id: int,
    payload: ArticleStatusUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    updated = ArticleService.update_status(db, article_id, payload.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Article not found")
    return updated
