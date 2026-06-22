from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.schemas.list import ListRead


class BoardBase(BaseModel):
    title: str = Field(
        ...,
        max_length=50,
        pattern=r"^[A-Za-z0-9_, ]+$"
    )


class BoardCreate(BoardBase):
    pass


class BoardRead(BoardBase):
    id: int
    group_id: int
    created_at: datetime
    lists: List["ListRead"] = []


class BoardUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None,
        max_length=50,
        pattern=r"^[A-Za-z0-9_, ]+$"
    )