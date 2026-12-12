from pydantic import BaseModel, ConfigDict
from typing import List as TypeList

class ListReorderRequest(BaseModel):
    board_id: int
    list_ids: TypeList[int]
    model_config = ConfigDict(from_attributes=True)

class TaskReorderRequest(BaseModel):
    list_id: int
    target_list_id: int 
    task_ids: TypeList[int]
    model_config = ConfigDict(from_attributes=True)