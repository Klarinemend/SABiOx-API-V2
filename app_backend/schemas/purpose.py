from pydantic import BaseModel
from typing import Optional

class PurposeCreate(BaseModel):
    objective: str
    motivation: Optional[str] = None
    intended_use: Optional[str] = None

class PurposeResponse(BaseModel):
    project_id: str
    next_step: str
