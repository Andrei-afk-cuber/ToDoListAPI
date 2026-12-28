from datetime import datetime, timezone
from pydantic import BaseModel, EmailStr, Field


# token data scheme
class TokenData(BaseModel):
    email: EmailStr


# token return scheme
class Token(BaseModel):
    access_token: str
    token_type: str


# user base scheme
class User(BaseModel):
    email: EmailStr


# user create scheme
class UserCreate(User):
    hashed_password: str


# public user scheme for output
class UserPublic(User):
    id: int
    is_active: bool
    created_at: datetime


# task base scheme
class TaskBase(BaseModel):
    title: str
    description: str


# task create scheme
class TaskCreate(TaskBase):
    id: int | None = None
    owner_id: int | None = None


# task update scheme
class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    is_done: bool | None = None


# task public scheme
class TaskPublic(TaskBase):
    id: int
    created_at: datetime
    updated_at: datetime
    is_done: bool


# task detail scheme
class TaskDetail(TaskUpdate):
    owner_id: int
    created_at: datetime
