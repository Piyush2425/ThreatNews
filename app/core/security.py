from datetime import datetime, timedelta, timezone
from hashlib import pbkdf2_hmac
from hmac import compare_digest
import os
from jose import jwt

from app.core.config import get_settings


def hash_password(password: str, salt: str | None = None) -> str:
    chosen_salt = salt or os.urandom(16).hex()
    digest = pbkdf2_hmac("sha256", password.encode("utf-8"), chosen_salt.encode("utf-8"), 120_000).hex()
    return f"{chosen_salt}${digest}"


def verify_password(password: str, hashed_password: str) -> bool:
    salt, digest = hashed_password.split("$", maxsplit=1)
    candidate = hash_password(password, salt=salt).split("$", maxsplit=1)[1]
    return compare_digest(candidate, digest)


def create_access_token(subject: str) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    settings = get_settings()
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
