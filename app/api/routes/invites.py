from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.member import MemberRead, MemberCreate, GroupRole
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_db
from app.api.deps import get_current_user
from app import crud
from app.models import User, GroupInvite
from datetime import datetime, timezone


router = APIRouter()

@router.post('/invite/{code}', response_model=MemberRead) # add accepted status code
async def join_group(code, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    stmt = select(GroupInvite).where(GroupInvite.code == code)
    result = await db.execute(stmt)
    invite = result.scalars().first()

    if invite is None:
        raise HTTPException(
            status_code=404,
            detail="Not found."
        )

    if invite.expires_at is not None and invite.expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="This invite link has expired."
        )

    if invite.max_uses is not None and invite.use_count >= invite.max_uses:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="This invite link has reached its maximum number of uses."
        )

    existing_member = await crud.get_member(db, invite.group_id, current_user.id)
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You are already a member of this group."
        )

    data = MemberCreate(
        group_id = invite.group_id,
        user_id = current_user.id,
        role = GroupRole(invite.granted_role)
    )

    await crud.add_member(db, member_data=data)
    invite.use_count += 1
    await db.commit()
    await db.refresh(invite)
    joined_member = await crud.get_member(db, data.group_id, data.user_id)

    return joined_member
    
    # return f"https://www.prello.com/groups/{invite.group_id}"

    

     
