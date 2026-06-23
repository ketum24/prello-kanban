from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserRead, UserCreate
from app.core.db import get_db
from app import crud
from app.models import User
from app.api.deps import get_current_user


router = APIRouter()


@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = await crud.get_user_by_username(db, user_data.username)

    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Username is already taken"
        )

    return await crud.create_user(db, user_data)


@router.get('/me', response_model=UserRead)
async def get_user_me(current_user: User = Depends(get_current_user)):
    return current_user
