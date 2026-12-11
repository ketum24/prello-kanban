from fastapi import Depends, status, HTTPException
from app import models
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas import user
from app.core.security import password_hash, oauth2_scheme, SECRET_KEY, ALGORITHM
from app.core.db import get_db
import jwt
from app.crud import get_user_by_id
from app.schemas.member import GroupRole
from typing import Annotated





def verify_pw(password, hashed_password):
    return password_hash.verify(password, hashed_password)


def require_editor(member):
    if not member or member.role not in (GroupRole.ADMIN, GroupRole.MEMBER):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )
    return member


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials or token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")

        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
    
    user = await get_user_by_id(db, user_id)

    if user is None:
        raise credentials_exception

    return user

CurrentUser = Annotated[models.User, Depends(get_current_user)]
