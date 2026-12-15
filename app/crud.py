from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, func, update, or_
from sqlalchemy.orm import selectinload
from app.models import User, Group, GroupInvite, Member, Board, Task, List
from app.schemas import user, group, member, board, task, list as list_schema
from app.schemas.member import GroupRole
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
    user_id = current_user.id

    member_group_ids = select(Member.group_id).where(Member.user_id == user_id)
    stmt = (
        select(Group)
        .where(or_(Group.id.in_(member_group_ids), Group.created_by_id == user_id))
        .options(selectinload(Group.members))
    )
    result = await db.execute(stmt)
    groups = result.scalars().unique().all()

    for group in groups:
        members = sorted(group.members, key=lambda m: (m.joined_at, m.user_id))
        caller = next((m for m in members if m.user_id == user_id), None)
        remaining = [m for m in members if m is not caller]

        if not remaining:
            # Nothing outlives the caller in this group, so delete it whole.
            await _delete_group_and_children(db, group.id)
            continue

        remaining_admins = [m for m in remaining if m.role == GroupRole.ADMIN]
        successor = remaining_admins[0] if remaining_admins else None

        if caller is not None and caller.role == GroupRole.ADMIN and successor is None:
            successor = remaining[0]
            successor.role = GroupRole.ADMIN

        if group.created_by_id == user_id:
            # Provenance must point at an admin; if the caller was not an admin
            # (or was no longer a member), promote the oldest remaining member.
            if successor is None:
                successor = remaining[0]
                successor.role = GroupRole.ADMIN
            group.created_by_id = successor.user_id

    # Session is configured with autoflush=False, so the succession changes above
    # must reach the database before the user row is deleted (Postgres enforces
    # the foreign keys; SQLite would hide the ordering bug).
    await db.flush()

    # Everything the caller leaves behind in surviving groups.
    await db.execute(
        update(Task).where(Task.assigned_to_id == user_id).values(assigned_to_id=None)
    )
    await db.execute(
        update(Task).where(Task.created_by == user_id).values(created_by=None)
    )
    await db.execute(delete(GroupInvite).where(GroupInvite.created_by == user_id))
    await db.execute(delete(Member).where(Member.user_id == user_id))
    await db.execute(delete(User).where(User.id == user_id))
    await db.commit()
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
    stmt = (
        select(Group)
        .where(Group.id == group_id)
        .options(
            selectinload(Group.members),
            selectinload(Group.boards).selectinload(Board.lists).selectinload(List.tasks),
        )
        .execution_options(populate_existing=True)
    )
    result = await db.execute(stmt)
    return result.scalars().first()




async def get_groups_by_creator_id(db: AsyncSession, creator_id: int):
    stmt = select(Group).where(Group.created_by_id == creator_id)
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_user_joined_groups(db: AsyncSession, user_id: int):
    stmt = (
        select(Group)
        .join(Member, Member.group_id == Group.id)
        .where(Member.user_id == user_id)
        .options(selectinload(Group.members), selectinload(Group.boards).selectinload(Board.lists)
                .selectinload(List.tasks))
    )
    result = await db.execute(stmt)
    return result.scalars().all()



async def update_group(db: AsyncSession, target_group: Group, group_update: group.GroupUpdate):
    update_data = group_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(target_group, field, value)

    await db.commit()
    await db.refresh(target_group)
    return target_group


async def _delete_group_and_children(db: AsyncSession, group_id: int):
    board_ids = select(Board.id).where(Board.group_id == group_id)
    list_ids = select(List.id).where(List.board_id.in_(board_ids))

    # Explicit child deletes keep SQLite and Postgres behaviour identical.
    await db.execute(delete(Task).where(Task.list_id.in_(list_ids)))
    await db.execute(delete(List).where(List.board_id.in_(board_ids)))
    await db.execute(delete(Board).where(Board.group_id == group_id))
    await db.execute(delete(GroupInvite).where(GroupInvite.group_id == group_id))
    await db.execute(delete(Member).where(Member.group_id == group_id))
    await db.execute(delete(Group).where(Group.id == group_id))


async def delete_group_cascade(db: AsyncSession, group_to_delete: Group):
    await _delete_group_and_children(db, group_to_delete.id)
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


async def get_group_members(db: AsyncSession, group_id: int):
    stmt = (
        select(Member)
        .where(Member.group_id == group_id)
        .options(selectinload(Member.user))
        .order_by(Member.joined_at, Member.user_id)
    )
    result = await db.execute(stmt)
    return result.scalars().all()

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
    stmt = select(Board).where(Board.id == board_id).options(
        selectinload(Board.lists).selectinload(List.tasks)
    )
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_boards_by_group_id(db: AsyncSession, group_id: int):
    stmt = select(Board).where(Board.group_id == group_id)
    result = await db.execute(stmt)
    return result.scalars().all()


# LIST CRUD FUNC

async def create_list(db: AsyncSession, list_data: list_schema.ListCreate):
    stmt = select(func.max(List.position)).where(List.board_id == list_data.board_id)
    result = await db.execute(stmt)
    max_position = result.scalar()
    next_position = (max_position + 1) if max_position is not None else 0

    new_list = List(
        title=list_data.title,
        board_id=list_data.board_id,
        position=next_position
    )
    db.add(new_list)
    await db.commit()
    await db.refresh(new_list)
    
    # Reload with tasks
    stmt = select(List).where(List.id == new_list.id).options(selectinload(List.tasks))
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_list_by_id(db: AsyncSession, list_id: int):
    stmt = select(List).where(List.id == list_id).options(selectinload(List.tasks))
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_lists_by_board_id(db: AsyncSession, board_id: int):
    stmt = select(List).where(List.board_id == board_id).options(selectinload(List.tasks))
    result = await db.execute(stmt)
    return result.scalars().all()


async def delete_list(db: AsyncSession, lst: List):
    await db.execute(delete(Task).where(Task.list_id == lst.id))
    await db.execute(delete(List).where(List.id == lst.id))
    await db.commit()
    return None


# TASK CRUD FUNC

async def create_task(db: AsyncSession, task_data: task.TaskCreate):
    stmt = select(func.max(Task.position)).where(Task.list_id == task_data.list_id)
    result = await db.execute(stmt)
    max_position = result.scalar()
    next_position = (max_position + 1) if max_position is not None else 0

    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        list_id=task_data.list_id,
        position=next_position,
        assigned_to_id=task_data.assigned_to_id,
        created_by=task_data.created_by_id,
        due_date=task_data.due_date
    )
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task)
    return new_task


async def get_task_by_id(db: AsyncSession, task_id: int):
    stmt = select(Task).where(Task.id == task_id)
    result = await db.execute(stmt)
    return result.scalars().first()


async def get_tasks_by_list_id(db: AsyncSession, list_id: int):
    stmt = select(Task).where(Task.list_id == list_id)
    result = await db.execute(stmt)
    return result.scalars().all()


async def update_task(db: AsyncSession, task_data: task.TaskUpdate, task_id: int):
    task = await get_task_by_id(db, task_id)
    if not task:
        return None

    update_data = task_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    await db.commit()
    await db.refresh(task)

    return task


async def delete_task(db: AsyncSession, task: Task):
    await db.delete(task)
    await db.commit()


async def get_tasks_by_member(db: AsyncSession, group_id: int, user_id: int):
    stmt = (
        select(Task)
        .join(List, Task.list_id == List.id)
        .join(Board, List.board_id == Board.id)
        .where(Board.group_id == group_id, Task.assigned_to_id == user_id)
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def get_active_tasks_for_user(db: AsyncSession, user_id: int):
    stmt = (
        select(
            Task.id,
            Task.title,
            Task.description,
            Task.due_date,
            Task.completed_at,
            Group.id.label("group_id"),
            Group.name.label("group_name"),
            Board.id.label("board_id"),
            Board.title.label("board_title"),
            List.id.label("list_id"),
            List.title.label("list_title"),
        )
        .join(List, Task.list_id == List.id)
        .join(Board, List.board_id == Board.id)
        .join(Group, Board.group_id == Group.id)
        .where(Task.assigned_to_id == user_id, Task.completed_at.is_(None))
        # Boolean sort puts false (dated) before true (null) on SQLite and Postgres.
        .order_by(Task.due_date.is_(None), Task.due_date, Task.title)
    )
    result = await db.execute(stmt)
    return result.mappings().all()
