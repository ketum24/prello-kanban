from pydantic import BaseModel
from typing import Optional, List

class Token(BaseModel):
    access_token: str
    token_type: str 


class TokenData(BaseModel):
    user_id: Optional[int] = None
    scopes: List[str] = [] # RBAC authorization.

