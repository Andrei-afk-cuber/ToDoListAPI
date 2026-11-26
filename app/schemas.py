from datetime import datetime
from pydantic import BaseModel, EmailStr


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