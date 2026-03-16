from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.user_repository import UserRepository


class AuthService:
    @staticmethod
    def register(db: Session, email: str, password: str, full_name: str | None):
        if UserRepository.get_by_email(db, email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        hashed = hash_password(password)
        return UserRepository.create(db, email=email, hashed_password=hashed, full_name=full_name)

    @staticmethod
    def login(db: Session, email: str, password: str) -> str:
        user = UserRepository.get_by_email(db, email)
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is disabled")
        return create_access_token(subject=str(user.id))
