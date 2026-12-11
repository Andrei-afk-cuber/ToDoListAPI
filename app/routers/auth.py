from typing import Annotated
from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from ..dependencies import get_session, get_current_active_user
from ..schemas import Token, UserCreate, UserPublic
from ..services.auth import authenticate_user
from ..config import settings
from ..security import create_access_token
from ..crud.users import create_user


router = APIRouter(prefix="/auth", tags=["auth"])


# login for access token
@router.post("/login")
async def login_for_access_token(
        form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
        session: get_session
) -> Token:
    user = await authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.jwt.access_token_expires)
    # TODO возможно лучше сделать передачу id, чтобы не было так много обращений к БД (точно сделать)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


# registration endpoint
@router.post("/register", response_model=UserPublic)
async def register_user(
        session: get_session,
        user_data: UserCreate
):
    try:
        user = await create_user(session, user_data)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with that email already exists",
        )
    return user


# check current user
@router.get("/me", response_model=UserPublic)
async def user_profile(
        current_user: get_current_active_user
):
    return current_user