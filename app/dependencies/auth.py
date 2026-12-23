from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token
from app.repositories.user_repository import UserRepository

security = HTTPBearer(auto_error=False)


def resolve_user(credentials, db):
    payload = decode_token(credentials.credentials) if credentials else None
    subject = payload.get("sub") if payload else None
    if not payload or payload.get("type") != "access" or not str(subject).isdigit():
        raise HTTPException(status_code=401, detail="Invalid or expired session",
                            headers={"WWW-Authenticate": "Bearer"})
    user = UserRepository().get_by_id(db=db, obj_id=int(subject))
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    return resolve_user(credentials, db)


def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    return resolve_user(credentials, db) if credentials else None


def require_roles(*roles):
    def checker(user=Depends(get_current_user)):
        if getattr(user, "role", "user") not in roles:
            raise HTTPException(status_code=403, detail="Access denied")
        return user
    return checker
