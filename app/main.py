from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.db.init_db import init_db

settings = get_settings()

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION, description="Cybersecurity News API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.on_event("startup")
def on_startup() -> None:
    setup_logging()
    init_db(seed_feeds=True)


@app.get("/")
def root():
    return {
        "message": "ThreatActix production API",
        "docs": "/docs",
        "api": settings.API_V1_PREFIX,
        "version": settings.APP_VERSION,
    }
