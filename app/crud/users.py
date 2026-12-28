from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import User
from ..schemas import UserCreate
from ..security import hash_password


# get user by email
async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalars().first()
    return user


# create new user
async def create_user(session: AsyncSession, user_data: UserCreate):
    # hash plain password
    user_data.hashed_password = hash_password(user_data.hashed_password)
    user = User(**user_data.model_dump())
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user
