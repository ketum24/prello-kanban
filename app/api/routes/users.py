from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
import app.schemas
import app.core
import app.crud


router = APIRouter()


@router.post('/register', response_model=app.schemas.user.UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(user_data:app.schemas.user.UserCreate, db: Session = Depends(app.core.db.get_db)):
    db_user = await app.crud.get_user_by_username(db, user_data.username)

    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Username is already taken"
        )

    return await app.crud.create_user(db, user_data)
