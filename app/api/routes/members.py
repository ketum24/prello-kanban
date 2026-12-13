from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.models import User, Group, Member
from app.schemas.member import MemberCreate, MemberListItem, MemberRead
from app.schemas.task import TaskRead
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


@router.get('/groups/{group_id}/members', response_model=List[MemberListItem])
async def get_group_roster(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    target_group = await crud.get_group_by_id(db, group_id=group_id)
    if not target_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found."
        )

    requester_member = await crud.get_member(db, group_id=group_id, user_id=current_user.id)
    if not requester_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    members = await crud.get_group_members(db, group_id=group_id)
    return [
        MemberListItem(
            user_id=member.user_id,
            username=member.user.username,
            role=member.role,
            joined_at=member.joined_at,
        )
        for member in members
    ]


@router.get('/groups/{group_id}/members/{user_id}/tasks', response_model=List[TaskRead])
async def get_member_tasks(
    group_id: int,
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    target_group = await crud.get_group_by_id(db, group_id=group_id)
    if not target_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found."
        )

    requester_member = await crud.get_member(db, group_id=group_id, user_id=current_user.id)
    if not requester_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied."
        )

    target_member = await crud.get_member(db, group_id=group_id, user_id=user_id)
    if not target_member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found in this group."
        )

    tasks = await crud.get_tasks_by_member(db, group_id=group_id, user_id=user_id)
    return tasks


@router.get('/groups/{group_id}/members/me', response_model=MemberRead)
async def get_my_membership(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    member = await crud.get_member(db, group_id=group_id, user_id=current_user.id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this group."
        )
    return member