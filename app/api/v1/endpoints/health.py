from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.common import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health():
    settings = get_settings()
    return HealthResponse(status="ok", app=settings.APP_NAME, version=settings.APP_VERSION, env=settings.ENV)


@router.get("/version")
def version():
    settings = get_settings()
    return {"app": settings.APP_NAME, "version": settings.APP_VERSION}
