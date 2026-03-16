from functools import lru_cache
import os

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError:
    BaseSettings = None
    SettingsConfigDict = None


if BaseSettings is not None:
    class Settings(BaseSettings):
        model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

        APP_NAME: str = "ThreatActix API"
        APP_VERSION: str = "2.0.0"
        ENV: str = "dev"
        API_V1_PREFIX: str = "/api/v1"

        DATABASE_URL: str = "sqlite:///./news.db"

        JWT_SECRET_KEY: str = "change-me-in-production"
        JWT_ALGORITHM: str = "HS256"
        ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

        DEFAULT_PAGE_SIZE: int = 20
        MAX_PAGE_SIZE: int = 100

        ARCHIVE_AFTER_DAYS: int = 30
else:
    class Settings:
        def __init__(self):
            self.APP_NAME = os.getenv("APP_NAME", "ThreatActix API")
            self.APP_VERSION = os.getenv("APP_VERSION", "2.0.0")
            self.ENV = os.getenv("ENV", "dev")
            self.API_V1_PREFIX = os.getenv("API_V1_PREFIX", "/api/v1")
            self.DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./news.db")
            self.JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
            self.JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
            self.ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", str(60 * 24)))
            self.DEFAULT_PAGE_SIZE = int(os.getenv("DEFAULT_PAGE_SIZE", "20"))
            self.MAX_PAGE_SIZE = int(os.getenv("MAX_PAGE_SIZE", "100"))
            self.ARCHIVE_AFTER_DAYS = int(os.getenv("ARCHIVE_AFTER_DAYS", "30"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
