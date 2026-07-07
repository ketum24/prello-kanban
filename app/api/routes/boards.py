from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models import Board, User
from app.schemas.board import BoardCreate, BoardRead
from app.schemas.member import GroupRole 
from app.core.db import get_db
from app.api.deps import get_current_user
from app import crud



router = APIRouter()


@router.post('/groups/{group_id}/boards', response_model=BoardRead, status_code=status.HTTP_201_CREATED)
async def create_board(
    group_id: int,
    board_data: BoardCreate, 
    db: AsyncSession = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):

    stmt = select(Board).where(Board.group_id == group_id, Board.title == board_data.title)
    result = await db.execute(stmt)
    existing_board = result.scalars().first()

    if existing_board:
        raise HTTPException(
            status_code = 400,
            detail = "Board names must be different from each other."
        )

    admin = await crud.get_member(db, group_id=group_id, user_id=current_user.id)


    if not admin or admin.role != GroupRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Unauthorized."
        )

    return await crud.create_board(db, board_data)

