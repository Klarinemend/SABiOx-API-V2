from pydantic import BaseModel

class RequirementDraftCreate(BaseModel):
    content: str

class RequirementDraftResponse(BaseModel):
    project_id: str
    version: int
    next_step: str
