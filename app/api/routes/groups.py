from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, GroupInvite
from app.schemas.group import GroupCreate, GroupRead, GroupUpdate
from app.core.db import get_db
from app.api.deps import get_current_user
from app import crud
from app.core.security import generate_url_code, PUBLIC_WEB_URL
from app.schemas.member import MemberCreate, GroupRole
from app.schemas.invite import GenerateCode
from datetime import datetime, timedelta, timezone


router = APIRouter()

# create group
@router.post('', response_model=GroupRead, status_code=status.HTTP_201_CREATED)
async def create_group(
    group_data: GroupCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Store user_id locally before db.commit() expires current_user
    user_id = current_user.id

    # Fetch all groups the current user has created and check for duplicate names
    existing_groups = await crud.get_groups_by_creator_id(db, current_user.id)
    existing_names = [g.name for g in existing_groups]
    if group_data.name in existing_names:
        raise HTTPException(
            status_code=400,
            detail="Group names must be different to each other.",
        )

    new_group = await crud.create_group(db, group_data, creator_id=user_id) 
    group_id = new_group.id

    # initialize membership
    member_data = MemberCreate(
        group_id=group_id,
        user_id=user_id,
        role=GroupRole.ADMIN
    )
    ''' old code
    new_member = await crud.add_member(db, member_data=member_data) # lazy loading fix.
    await db.refresh(new_group, attribute_names=["members", "boards"])
    return new_group
    '''
    # new code
    new_member = await crud.add_member(db, member_data=member_data)
    return await crud.get_group_by_id(db, group_id)






# get all joined groups for current user
@router.get('', response_model=list[GroupRead])
async def get_user_groups(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await crud.get_user_joined_groups(db, current_user.id)


# get group

@router.get('/{group_id}', response_model=GroupRead)
async def get_group(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_group = await crud.get_group_by_id(db, group_id)

    if not target_group:
        raise HTTPException(
            status_code=404,
            detail="Group not found"
        )

    return target_group


@router.delete('/{group_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(
    group_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_group = await crud.get_group_by_id(db, group_id)
    if not target_group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found."
        )

    member = await crud.get_member(db, group_id=group_id, user_id=current_user.id)
    if not member or member.role != GroupRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only group admins can delete groups."
        )

    await crud.delete_group_cascade(db, target_group)
    return Response(status_code=status.HTTP_204_NO_CONTENT)





# INVITE LINK

# create unique invite links as group admins
@router.post('/{group_id}/invites', status_code=status.HTTP_201_CREATED)
async def create_invite_link(
    group_id: int,
    payload: GenerateCode,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    admin = await crud.get_member(db, group_id, current_user.id)

    if not admin:
        raise HTTPException(
            status_code=404,
            detail="Member not found in this group."
        )

    if admin.role != GroupRole.ADMIN:
        raise HTTPException(
            status_code=403, 
            detail="Only group admins can generate invite link."
        )

    url_code = generate_url_code()

    stmt = select(GroupInvite).where(GroupInvite.code == url_code)
    result = await db.execute(stmt)
    existing_invite = result.scalars().first()

    # by default invite links are active for 7 days, has no use limit (have to check orm models tho)
    if existing_invite is None:
        new_invite = GroupInvite(
            group_id=group_id,
            code=url_code,
            created_by=current_user.id,
            granted_role=payload.granted_role,
            max_uses=payload.max_uses,
            expires_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=7),
        )

        db.add(new_invite)
        await db.commit()
        await db.refresh(new_invite)

        return f"{PUBLIC_WEB_URL}/invite/{url_code}"



    
    



