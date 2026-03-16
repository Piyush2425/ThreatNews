from fastapi import APIRouter

from app.api.v1.endpoints import admin, auth, feeds, health, history, news, preferences, search, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(feeds.router)
api_router.include_router(news.router)
api_router.include_router(history.router)
api_router.include_router(preferences.router)
api_router.include_router(search.router)
api_router.include_router(admin.router)
