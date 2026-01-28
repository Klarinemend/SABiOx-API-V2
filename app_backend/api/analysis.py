from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB, RequirementDraftDB, AnalyzedRequirementDB
from app_backend.schemas.analysis import AnalyzedRequirementCreate, AnalyzedRequirementResponse
from app_backend.core.state import can_execute_step
from app_backend.core.versioning import (
    get_next_analyzed_requirement_version,
    deactivate_previous_analyzed_requirements
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=AnalyzedRequirementResponse)
def analyze_requirements(project_id: str, analysis: AnalyzedRequirementCreate, db: Session = Depends(get_db)):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    # ✅ Etapa correta
    if not can_execute_step(project.current_step, "ANALYZE_REQUIREMENTS"):
        raise HTTPException(status_code=400, detail="Etapa inválida para análise de requisitos")

    draft = (
        db.query(RequirementDraftDB)
        .filter(
            RequirementDraftDB.project_id == project_id,
            RequirementDraftDB.is_active == True
        )
        .first()
    )
    if not draft:
        raise HTTPException(status_code=400, detail="Nenhum draft ativo encontrado (Etapa 4).")

    deactivate_previous_analyzed_requirements(db, project_id)
    version = get_next_analyzed_requirement_version(db, project_id)

    analyzed = AnalyzedRequirementDB(
        id=str(uuid4()),
        project_id=project_id,
        draft_version=draft.version,
        description=analysis.description,
        requirement_type=analysis.requirement_type,
        conflicts=analysis.conflicts,
        dependencies=analysis.dependencies,
        version=version,
        is_active=True
    )
    db.add(analyzed)
    db.commit()

    # não avança etapa aqui (o avanço “oficial” pode ser pelo chat)
    return {"project_id": project_id, "version": version, "next_step": "PRIORITIZE_REQUIREMENTS"}
