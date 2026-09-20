from typing import Any, Dict

from pydantic import BaseModel, ConfigDict


class AreaBase(BaseModel):
    action: str
    action_config: Dict[str, Any]
    reaction: str
    reaction_config: Dict[str, Any]

class AreaCreate(AreaBase):
    pass

class AreaRead(AreaBase):
    id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)