from pydantic import BaseModel
from typing import Optional
from app.schemas.member import GroupRole

class GenerateCode(BaseModel):
    # group_id: int,  path parameter
    # code, api generates it on the spot
    # created_by, current user dependency
    granted_role: GroupRole = GroupRole.VIEWER
    max_uses: Optional[int] = None
    # expires_at: Optional

