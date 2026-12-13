from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class GroupRole(str, Enum):
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"
    model_config = ConfigDict(from_attributes=True)

class MemberBase(BaseModel):
    user_id: int
    group_id: int
    role: GroupRole = GroupRole.MEMBER
    model_config = ConfigDict(from_attributes=True)


class MemberCreate(BaseModel):
    user_id: int
    group_id: int
    role: GroupRole = GroupRole.MEMBER


class MemberRead(MemberBase):
    joined_at: datetime
    model_config = ConfigDict(from_attributes=True)


class MemberUpdate(BaseModel):
    role: Optional[GroupRole] = Field(default=None)


class MemberListItem(BaseModel):
    user_id: int
    username: str
    role: GroupRole
    joined_at: datetime



