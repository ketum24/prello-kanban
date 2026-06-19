from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from board import BoardRead


class GroupBase(BaseModel):
    name: str = Field(
        ...,
        max_length=30,
        pattern=r"^[A-Zz-a0-9_ ]+$"
    )
    description: str = Field(
        ...,
        max_length=250,
        pattern=r"^[A-Zz-a0-9_,. ]+$"
    )


class GroupCreate(GroupBase):
    pass


class GroupRead(GroupBase):
    id: int
    created_by_id: int
    created_at: datetime
    boards: List["BoardRead"] = []
    class Config:
        from_attributes = True


class GroupUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        max_length=30,
        pattern=r"^[A-Zz-a0-9_ ]+$"
    )
    description: str = Field(
        default=None,
        max_length=250,
        pattern=r"^[A-Zz-a0-9_,. ]+$"
    )