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


async def get_user_by_username(db: Session, username: str):
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_user_by_email(db: Session, email: str):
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


'''

GROUP CRUD FUNCTIONS

'''
async def create_group(db: Session, group_data: group.GroupCreate):
    new_group = Group(
        name=group_data.name,
        description=group_data.description
    )
    db.add(new_group)
    await db.commit()
    await db.refresh(new_group)
    return new_group


async def get_group_by_id(db: Session, group_id: int):
    stmt = select(Group).where(Group.id == group_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_groups_by_creator_id(db: Session, creator_id: int)
    stmt = select(Group).where(Group.created_by_id == creator_id)
    result = await db.execute(stmt)
    return result.scalars().all()


async def update_group(db: Session, the_group: Group, group_update: group.GroupUpdate):
    update_data = group_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(the_group, field, value)

    await db.commit()
    await db.refresh(the_group)
    return group


async def delete_group(db: Session, delete_group: Group):
    stmt = delete(Group).where(Group.id == delete_group.id)
    result = await db.execute(stmt)
    return None

