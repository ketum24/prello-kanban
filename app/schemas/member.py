from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from enum import enum


class GroupRole(str, enum):
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class MemberBase(BaseModel):
    user_id: int
    group_id: int
    role: GroupRole = GroupRole.Member


class MemberCreate(BaseModel):
    pass


class MemberRead(MemberBase):
    class Config:
        from_attributes = True


