from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator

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
    list_id: Optional[int] = None
    position: Optional[int] = None
    assigned_to_id: Optional[int] = None
    completed_at: Optional[datetime] = None