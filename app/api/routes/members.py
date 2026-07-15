from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.models import User, Group, Member
from app.schemas.member import MemberCreate, MemberRead
from app.core.db import get_db
from app.api.deps import get_current_user
from app import crud


router = APIRouter()


# delete or get the member endpoints
# @router.get('/groups/{group_id}/members/{}', status_code=status.HTTP_201_CREATED)
# async def create_invite_link 



@router.get('/groups')
async def get_member_groups(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stmt = select(Member).where(Member.user_id == current_user.id).options(selectinload(Member.group))
    result = await db.execute(stmt)
    memberships = result.scalars().all()
    
    response_data = []
    for member in memberships:
        response_data.append({
            "group_id": member.group_id,
            "group_name": member.group.name,
            "description": member.group.description,
            "member_role": member.role,
            "joined_at": member.joined_at,
        })
    return response_data