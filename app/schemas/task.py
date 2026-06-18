from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class TaskBase(BaseModel):
    title: str = Field(
        ...,
        min_length=5,
        max_length=50,
        pattern=r"^[A-Za-z0-9, ]+$"
    )
    description: str = Field(
        ...,
        min_length=5,
        max_length=250,
        pattern=r"^[A-Za-z0-9,.? ]+$"
    )
    list_id: int
    position: int = 0
    assigned_to_id: Optional[int] 


class TaskCreate(TaskBase):
    created_by_id: int
    due_date: Optional[datetime]


class TaskRead(TaskCreate):
    id: int
    completed_at: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title:  Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=50,
        pattern=r"^[A-Za-z0-9, ]+$"
    )
    description: Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=250,
        pattern=r"^[A-Za-z0-9,.? ]+$"
    )
    list_id: Optional[int] 
    position: Optional[int] 
    assigned_to_id: Optional[int] 
    completed_at: Optional[datetime]