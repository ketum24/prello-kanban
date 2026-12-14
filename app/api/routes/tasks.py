from fastapi import APIRouter, HTTPException, Depends, Response, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, Task
from app.schemas.reorder import TaskReorderRequest
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.schemas.member import GroupRole
from app.core.db import get_db
from app.api.deps import get_current_user, require_editor
from app import crud
from typing import List as TypingList

router = APIRouter()


async def validate_assignee(db: AsyncSession, group_id: int, assigned_to_id: int | None):
    if assigned_to_id is None:
        return

    assignee = await crud.get_member(db, group_id=group_id, user_id=assigned_to_id)
    if not assignee:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assignee must be a member of this group."
        )


@router.post('/lists/{list_id}/tasks', response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    list_id: int,
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify the list exists
    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found."
        )

    # Verify the board exists
    board = await crud.get_board(db, board_id=lst.board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    # Verify user permissions
    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    require_editor(member)

    # Ensure list_id matches URL path parameter
    if task_data.list_id != list_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="list_id in body must match list_id in URL."
        )

    await validate_assignee(db, group_id=board.group_id, assigned_to_id=task_data.assigned_to_id)
    
    task_data.created_by_id = current_user.id

    return await crud.create_task(db, task_data)

# Get every task on a list
@router.get('/lists/{list_id}/tasks')
async def get_list_tasks(
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst: 
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found."
        )

   # Verify board exists
    board = await crud.get_board(db, board_id=lst.board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    # Verify user permissions
    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )
    
    lst_tasks = await crud.get_tasks_by_list_id(db, list_id=list_id)
    if not lst_tasks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This list doesn't have any task."
        )

    return lst_tasks

@router.get('/lists/{list_id}/tasks/{task_id}', response_model=TaskRead)
async def get_task(
    list_id: int,
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify list exists
    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found."
        )

    # Verify board exists
    board = await crud.get_board(db, board_id=lst.board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    # Verify user permissions
    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    # Fetch task
    tsk = await crud.get_task_by_id(db, task_id=task_id)
    if not tsk or tsk.list_id != list_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found in this list."
        )

    return tsk



@router.patch('/lists/{list_id}/tasks/{task_id}', response_model=TaskRead)
async def patch_task(
    list_id: int,
    task_id: int,
    new_data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found."
        )

    board = await crud.get_board(db, board_id=lst.board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    # Verify user permissions
    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    if not (member.role == GroupRole.ADMIN or member.role == GroupRole.MEMBER):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized"
        )

    # Fetch task
    tsk = await crud.get_task_by_id(db, task_id=task_id)
    if not tsk or tsk.list_id != list_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found in this list."
        )

    await validate_assignee(db, group_id=board.group_id, assigned_to_id=new_data.assigned_to_id)

    task_update = await crud.update_task(db, task_data=new_data, task_id=task_id)
    return task_update


@router.delete('/lists/{list_id}/tasks/{task_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    list_id: int,
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found."
        )

    board = await crud.get_board(db, board_id=lst.board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    require_editor(member)

    tsk = await crud.get_task_by_id(db, task_id=task_id)
    if not tsk or tsk.list_id != list_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found in this list."
        )

    await crud.delete_task(db, task_id=task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{group_id}/tasks/reorder")
async def reorder_tasks(payload: TaskReorderRequest,
                        group_id: int,
                        db: AsyncSession = Depends(get_db),
                        current_user: User = Depends(get_current_user)):
    
    member = await crud.get_member(db, group_id=group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    require_editor(member)

    # Move/renumber the tasks that now live in the target list.
    for index, task_id in enumerate(payload.task_ids):
        stmt = (
            update(Task)
            .where(Task.id == task_id)
            .values(position=index, list_id=payload.target_list_id)
        )
        await db.execute(stmt)

    # Tasks left behind in the source list would otherwise keep their old
    # positions, which can collide with the renumbered ones.
    if payload.task_ids and payload.list_id != payload.target_list_id:
        stmt = (
            select(Task)
            .where(Task.list_id == payload.list_id, Task.id.notin_(payload.task_ids))
            .order_by(Task.position)
        )
        remaining = (await db.execute(stmt)).scalars().all()
        for index, task in enumerate(remaining):
            task.position = index

    await db.commit()
    return {"status": "success", "message": "Reorder was successfull!"}


