from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from app.models import User, Group, Member, Board, Task
from app.schemas import user, group, member, board, task
from app.core import security


# USER CRUD FUNCTIONS
async def create_user(db: AsyncSession, user_data: user.UserCreate):
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=security.pw_hasher(user_data.password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


async def get_user_by_id(db: AsyncSession, user_id:int):
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_user_by_username(db: AsyncSession, username: str):
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_user_by_email(db: AsyncSession, email: str):
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    return result.scalars().first()


async def update_current_user(db: AsyncSession, current_user: User, user_update: user.UserUpdate):
    update_data = user_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "password":
            current_user.hashed_password = security.pw_hasher(user_update.password)
        else:
            setattr(current_user, field, value)

    await db.commit()
    await db.refresh(current_user)
    return current_user


async def delete_current_user(db: AsyncSession, current_user: User):
    stmt = delete(User).where(User.id == current_user.id)
    result = await db.execute(stmt)
    return None



#GROUP CRUD FUNCTIONS
async def create_group(db: AsyncSession, group_data: group.GroupCreate, creator_id: int):
    new_group = Group(
        name=group_data.name,
        description=group_data.description,
        created_by_id=creator_id
    )
    db.add(new_group)
    await db.commit()
    await db.refresh(new_group)
    # Re-fetch with boards eagerly loaded so GroupRead serialization works
    stmt = select(Group).where(Group.id == new_group.id).options(selectinload(Group.boards))
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_group_by_name(db: AsyncSession, name: str):
    stmt = select(Group).where(Group.name == name)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_group_by_id(db: AsyncSession, group_id: int):
    stmt = select(Group).where(Group.id == group_id).options(selectinload(Group.boards))
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_groups_by_creator_id(db: AsyncSession, creator_id: int):
    stmt = select(Group).where(Group.created_by_id == creator_id)
    result = await db.execute(stmt)
    return result.scalars().all()


async def update_group(db: AsyncSession, target_group: Group, group_update: group.GroupUpdate):
    update_data = group_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(target_group, field, value)

    await db.commit()
    await db.refresh(target_group)
    return target_group


async def delete_group(db: AsyncSession, group_to_delete: Group):
    stmt = delete(Group).where(Group.id == group_to_delete.id)
    await db.execute(stmt)
    await db.commit()
    return None


# MEMBER CRUD FUNTIONS
async def add_member(db: AsyncSession, member_data: member.MemberCreate):
    new_member = Member(
        group_id = member_data.group_id,
        user_id = member_data.user_id,
        role = member_data.role
    )

    db.add(new_member)
    await db.commit()
    await db.refresh(new_member)

    return new_member


async def get_member(db: AsyncSession, group_id: int, user_id: int):
    stmt = select(Member).where(Member.group_id == group_id, Member.user_id == user_id)
    result = await db.execute(stmt)
    return result.scalars().first()

# returning names of the members instead of ids might be better design choice


# write update member function, especially important for changing roles of members!!!

async def remove_member(db: AsyncSession, member_data: Member):
    stmt = delete(Member).where(Member.group_id == member_data.group_id, Member.user_id == member_data.user_id)
    await db.execute(stmt)
    await db.commit()
    return None


# BOARD CRUD FUNC

async def create_board(db: AsyncSession, board_data: board.BoardCreate):
    new_board = Board(
        title=board_data.title,
        group_id=board_data.group_id
    )

    db.add(new_board)
    await db.commit()
    await db.refresh(new_board)

    stmt = select(Board).where(Board.id == new_board.id).options(selectinload(Board.group), selectinload(Board.lists))
    result = await db.execute(stmt)
    return result.scalars().first()



async def get_board(db: AsyncSession, board_id: int):
    stmt = select(Board).where(Board.id == board_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_boards_by_group_id(db: AsyncSession, group_id: int):
    stmt = select(Board).where(Board.group_id == group_id)
    result = await db.execute(stmt)
    return result.scalars().all()