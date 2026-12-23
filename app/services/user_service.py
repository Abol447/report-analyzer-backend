import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserCreateDB
from app.core.security import hash_password

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def create(self, db: Session, data_in: UserCreate):
        try:
            if self.repo.first_by(db=db, email=str(data_in.email).lower()):
                raise HTTPException(status_code=409, detail="Email already registered")
            password_hash = hash_password(data_in.password)
            user_data = UserCreateDB(
                email=str(data_in.email).lower(),
                full_name=data_in.full_name,
                password_hash=password_hash,
            )
            user = self.repo.create(db, user_data)
            return user
        except HTTPException:
            raise
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="Email already registered")
        except Exception as e:
            db.rollback()
            logger.exception("Failed to create user")
            raise HTTPException(status_code=500, detail="Registration failed")
