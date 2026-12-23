from fastapi import HTTPException
from passlib.exc import UnknownHashError
from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, repo=None):
        self.repo = repo or UserRepository()

    def login(self, db, credentials):
        user = self.repo.first_by(db=db, email=str(credentials.email).lower())
        valid = False
        if user:
            try:
                valid = verify_password(credentials.password, user.password_hash)
            except (ValueError, UnknownHashError):
                valid = False
        if not valid:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account is inactive")
        return {
            "access_token": create_access_token({"sub": str(user.id), "type": "access"}),
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }
