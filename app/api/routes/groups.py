from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User
from app.schemas.group import GroupCreate, GroupRead, GroupUpdate
from app.core.db import get_db
from app.api.deps import get_current_user
from app import crud


router = APIRouter()


@router.post('', response_model=GroupRead, status_code=status.HTTP_201_CREATED)
async def create_group(
    group_data: GroupCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Fetch all groups the current user has created and check for duplicate names
    existing_groups = await crud.get_groups_by_creator_id(db, current_user.id)
    existing_names = [g.name for g in existing_groups]
    if group_data.name in existing_names:
        raise HTTPException(
            status_code=400,
            detail="Group names must be different to each other.",
        )

    return await crud.create_group(db, group_data, creator_id=current_user.id)


@router.get('/{group_id}', response_model=GroupRead)
async def get_group(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    group_found = await crud.get_group_by_id(db, group_id)

    if not group_found:
        raise HTTPException(
            status_code=404,
            detail="Group not found"
        )

    return group_found


