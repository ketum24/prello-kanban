from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from app.schemas.task import TaskRead   

class ListBase(BaseModel):
    title: str = Field(
        ..., 
        max_length=30, 
        pattern=r"^[A-Za-z0-9, ]+$"
    )
    board_id: int
    position: int = 0


class ListCreate(ListBase):
    pass 


class ListRead(ListBase):
    id: int
    created_at: datetime
    tasks: Optional[List["TaskRead"]] = []
    model_config = ConfigDict(from_attributes=True)



class ListUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None, 
        max_length=30, 
        pattern=r"^[A-Za-z0-9, ]+$"
    )
    position: Optional[int] 