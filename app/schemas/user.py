from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserCreate(BaseModel):
    full_name: str = Field(min_length=3, max_length=150)

    email: EmailStr

    password: str = Field(min_length=8, max_length=128)


class UserCreateDB(BaseModel):
    full_name: str = Field(min_length=3, max_length=150)

    email: EmailStr

    password_hash: str = Field(min_length=1, max_length=255)


class UserLogin(BaseModel):
    email: EmailStr

    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=3, max_length=150)

    email: EmailStr | None = None


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
