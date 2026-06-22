from pydantic import BaseModel, Field, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional, List
from app.schemas.group import GroupRead
from app.schemas.task import TaskRead


class UserBase(BaseModel):
    username: str = Field(
        ...,
        min_length=6,
        max_length=30,
        pattern=r"^[A-Za-z0-9_]+$",
        description="Username can only include letters, numbers and underscores."
    )
    email: EmailStr



class UserCreate(UserBase):
    password: str = Field(
        ...,
        min_length=8,
        max_length=100
    )


class UserRead(UserBase):
    id: int
    group: Optional[List["GroupRead"]] = None
    task: Optional[List["TaskRead"]] = None
    '''class Config:
        from_attributes = True'''
    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    username: Optional[str] = Field(
        default=None,
        min_length=6,
        max_length=30,
        pattern=r"^[A-Za-z0-9_]+$",
        description="Username can only include letters, numbers and underscores."
    )
    email: Optional[EmailStr] = Field(
        default=None,
        description="Users' email address (optional)"
    )
    password: Optional[str] = Field(
        default=None,
        min_length=8,
        max_length=100,
    )




