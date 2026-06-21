from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Sessionn
import schemas
import core
import crud


router = APIRouter()


@router.post('/register', response_model=schemas.UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(user_data:user.UserCreate, db: Session = Depends(db.get_db)):
    db_user = await crud.get_user_by_username(db, user_data.username)

    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Username is already taken"
        )

    return await crud.create_user(db, user_data)
