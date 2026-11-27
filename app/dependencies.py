from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError

from .database import session_factory
from .security import decode_token
from .schemas import TokenData
from .crud.users import get_user_by_email
from .models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# get session dependency
async def get_session_dep():
    async with session_factory() as session:
        yield session

get_session = Annotated[AsyncSession, Depends(get_session_dep)]


# get current user dependency
async def get_current_user_dep(
        token: Annotated[str, Depends(oauth2_scheme)],
        session: get_session
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        email = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except InvalidTokenError:
        raise credentials_exception
    user = await get_user_by_email(session, token_data.email)
    if user is None:
        raise credentials_exception
    return user

get_current_user = Annotated[User, Depends(get_current_user_dep)]


# get current active user dependency
async def get_current_active_user_dep(
        current_user: get_current_user
):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    return current_user

get_current_active_user = Annotated[User, Depends(get_current_active_user_dep)]