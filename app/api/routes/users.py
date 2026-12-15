from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.user import UserRead, UserCreate
from app.schemas.task import MyTaskRead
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


@router.get('/me/tasks', response_model=list[MyTaskRead])
async def get_my_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await crud.get_active_tasks_for_user(db, current_user.id)


@router.delete('/me', status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_me(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await crud.delete_current_user(db, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
