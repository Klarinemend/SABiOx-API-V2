from pydantic import BaseModel
from typing import Optional

class ScopeCreate(BaseModel):
    domain_description: str
    in_scope: str
    out_scope: Optional[str] = None
    stakeholders: Optional[str] = None
    context: Optional[str] = None

class ScopeResponse(BaseModel):
    project_id: str
    version: int
    next_step: str
