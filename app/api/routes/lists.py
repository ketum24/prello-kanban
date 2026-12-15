from fastapi import APIRouter, HTTPException, Depends, Response, status
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List as TypingList
from app.models import User, List
from app.schemas.list import ListCreate, ListRead
from app.schemas.member import GroupRole
from app.core.db import get_db
from app.api.deps import get_current_user, require_editor
from app import crud
from app.schemas.reorder import ListReorderRequest

router = APIRouter()

@router.post('/boards/{board_id}/lists', response_model=ListRead, status_code=status.HTTP_201_CREATED)
async def create_list(
    board_id: int,
    list_data: ListCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify the board exists and matches route
    board = await crud.get_board(db, board_id=board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    # Verify user is a member of the group the board belongs to
    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    require_editor(member)

    # Ensure list_data.board_id matches route parameter
    if list_data.board_id != board_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="board_id in body must match board_id in URL."
        )

    return await crud.create_list(db, list_data)


@router.get('/boards/{board_id}/lists', response_model=TypingList[ListRead]) # TypingList, List model ...
async def get_board_lists(
    board_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify board exists
    board = await crud.get_board(db, board_id=board_id)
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

    stmt = select(List).where(List.board_id == board_id).options(selectinload(List.tasks)).order_by(List.position)
    result = await db.execute(stmt)
    lst_list = result.scalars().all()

    # Fetch list
    if not lst_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No list found on this board."
        )
    
    return lst_list


@router.get('/boards/{board_id}/lists/{list_id}', response_model=ListRead)
async def get_list(
    board_id: int,
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify board exists
    board = await crud.get_board(db, board_id=board_id)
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

    # Fetch list
    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst or lst.board_id != board_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found on this board."
        )

    return lst


@router.delete('/boards/{board_id}/lists/{list_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_list(
    board_id: int,
    list_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    board = await crud.get_board(db, board_id=board_id)
    if not board:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Board not found."
        )

    member = await crud.get_member(db, group_id=board.group_id, user_id=current_user.id)
    if not member or member.role != GroupRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only group admins can delete lists."
        )

    lst = await crud.get_list_by_id(db, list_id=list_id)
    if not lst or lst.board_id != board_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="List not found on this board."
        )

    await crud.delete_list(db, lst)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/boards/{board_id}/lists/reorder") #response_model=TypingList[ListRead])
async def reorder_lists(board_id: int,
                        payload: ListReorderRequest, 
                        db: AsyncSession = Depends(get_db), 
                        current_user: User = Depends(get_current_user)):
    board = await crud.get_board(db, board_id=board_id)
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

    if payload.board_id != board_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="board_id in body must match board_id in URL."
        )

    for index, list_id in enumerate(payload.list_ids):
        stmt = (
            update(List)
            .where(List.id == list_id, List.board_id == payload.board_id)
            .values(position=index)
        )   
        result = await db.execute(stmt)
    
    await db.commit()
    return {"status": "success", "message": "Reorder was successfull!"}