from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from app.schemas.board import BoardRead
from app.schemas.member import MemberRead


class GroupBase(BaseModel):
    name: str = Field(
        ...,
        max_length=30,
        pattern=r"^[A-Za-z0-9_ ]+$"
    )
    description: str = Field(
        ...,
        max_length=250,
        pattern=r"^[A-Za-z0-9_,.\-& ]+$"
    )


class GroupCreate(GroupBase):
    pass


class GroupRead(GroupBase):
    id: int
    created_by_id: int
    created_at: datetime
    members: List["MemberRead"] = []
    boards: List["BoardRead"] = []
    model_config = ConfigDict(from_attributes=True)



class GroupUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        max_length=30,
        pattern=r"^[A-Za-z0-9_ ]+$"
    )
    description: Optional[str] = Field(
        default=None,
        max_length=250,
        pattern=r"^[A-Za-z0-9_,.\-& ]+$"
    )