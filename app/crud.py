from sqlalchemy.orm import Session
from sqlalchemy import select, delete
from app.models import User, Group, Member, Board, Task
from app.schemas import user, group, member, board, task
from app.core import security


'''

USER CRUD FUNCTIONS

'''
async def create_user(db: Session, user_data: user.UserCreate):
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=security.pw_hasher(user_data.password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


async def get_user_by_id(db: Session, user_id:int):
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_user_by_username(db: Session, username:user.UserBase.username):
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_user_by_email(db: Session, email:user.UserBase.email):
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    return result.scalars().first()


async def update_current_user(db: Session, current_user: User, user_update: user.UserUpdate):
    update_data = user_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "password":
            current_user.hashed_password = security.pw_hasher(user_update.password)
        else:
            setattr(current_user, field, value)

    await db.commit()
    await db.refresh(current_user)
    return current_user


async def delete_current_user(db: Session, current_user: User):
    stmt = delete(User).where(User.id == current_user.id)
    result = await db.execute(stmt)
    return None

