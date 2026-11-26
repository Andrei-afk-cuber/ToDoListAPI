from ..security import verify_password
from ..crud.users import get_user_by_email


# authenticate user
async def authenticate_user(session, email: str, password: str):
    user = await get_user_by_email(session, email)
    if not user:
        verify_password(password, "DUMMY_HASH")
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


