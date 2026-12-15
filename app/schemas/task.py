from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator

from datetime import datetime, timezone
from typing import Optional, List


def as_naive_utc(value):
    if value is not None and value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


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
    assigned_to_id: Optional[int] = None


class TaskCreate(TaskBase):
    created_by_id: Optional[int] = None
    due_date: Optional[datetime] = None

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value):
        return as_naive_utc(value)


class TaskRead(TaskCreate):
    id: int
    position: int
    completed_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode='before')
    @classmethod
    def map_created_by(cls, data: any) -> any:
        if hasattr(data, 'created_by') and not hasattr(data, 'created_by_id'):
            # When loaded from ORM
            setattr(data, 'created_by_id', data.created_by)
        elif isinstance(data, dict) and 'created_by' in data and 'created_by_id' not in data:
            data['created_by_id'] = data['created_by']
        return data


class MyTaskRead(BaseModel):
    id: int
    title: str
    description: str
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    group_id: int
    group_name: str
    board_id: int
    board_title: str
    list_id: int
    list_title: str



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
    assigned_to_id: Optional[int] = None
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value):
        return as_naive_utc(value)

    @field_validator("completed_at")
    @classmethod
    def normalize_completed_at(cls, value):
        return as_naive_utc(value)