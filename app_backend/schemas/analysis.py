from pydantic import BaseModel
from typing import Optional

# Schemas for analysis-related data models.
# AnalysisCreate / AnalysisResponse
# Usados para análise narrativa consolidada (Etapa 5 via chat)

class AnalyzedRequirementCreate(BaseModel):
    description: str
    requirement_type: str
    conflicts: Optional[str] = None
    dependencies: Optional[str] = None

class AnalyzedRequirementResponse(BaseModel):
    project_id: str
    version: int
    next_step: str


class AnalysisCreate(BaseModel):
    analysis_text: str

class AnalysisResponse(BaseModel):
    project_id: str
    version: int
    next_step: str
