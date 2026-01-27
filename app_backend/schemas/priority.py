from pydantic import BaseModel
from typing import Optional

class RequirementPriorityCreate(BaseModel):
    requirement_ref: str
    priority_level: int
    justification: Optional[str] = None

class RequirementPriorityResponse(BaseModel):
    project_id: str
    version: int
    next_step: str
