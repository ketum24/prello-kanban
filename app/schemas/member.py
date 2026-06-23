from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class GroupRole(str, Enum):
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class MemberBase(BaseModel):
    user_id: int
    group_id: int
    role: GroupRole = GroupRole.MEMBER


class MemberCreate(BaseModel):
    pass


class MemberRead(MemberBase):
    joined_at: datetime
    model_config = ConfigDict(from_attributes=True)



