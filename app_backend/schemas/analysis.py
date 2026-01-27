from pydantic import BaseModel
from typing import Optional

class AnalyzedRequirementCreate(BaseModel):
    description: str
    requirement_type: str
    conflicts: Optional[str] = None
    dependencies: Optional[str] = None

class AnalyzedRequirementResponse(BaseModel):
    project_id: str
    version: int
    next_step: str
