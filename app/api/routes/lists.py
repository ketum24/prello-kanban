from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User
from app.schemas.list import ListCreate, ListRead
from app.core.db import get_db
from app.api.deps import get_current_user
from app import crud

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

    # Ensure list_data.board_id matches route parameter
    if list_data.board_id != board_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="board_id in body must match board_id in URL."
        )

    return await crud.create_list(db, list_data)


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
