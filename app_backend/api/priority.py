from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import (
    ProjectDB,
    AnalyzedRequirementDB,
    RequirementPriorityDB
)
from app_backend.schemas.priority import (
    RequirementPriorityCreate,
    RequirementPriorityResponse
)
from app_backend.core.state import can_execute_step
from app_backend.core.versioning import (
    get_next_priority_version,
    deactivate_previous_priorities
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=RequirementPriorityResponse)
def prioritize_requirements(
    project_id: str,
    priority: RequirementPriorityCreate,
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    if not can_execute_step(project.current_step, "ANALYZE_REQUIREMENTS"):
        raise HTTPException(
            status_code=400,
            detail="Etapa inválida para priorização de requisitos"
        )

    analysis = (
        db.query(AnalyzedRequirementDB)
        .filter(
            AnalyzedRequirementDB.project_id == project_id,
            AnalyzedRequirementDB.is_active == True
        )
        .first()
    )

    if not analysis:
        raise HTTPException(
            status_code=400,
            detail="Nenhuma análise ativa encontrada"
        )

    deactivate_previous_priorities(db, project_id)
    version = get_next_priority_version(db, project_id)

    prio = RequirementPriorityDB(
        id=str(uuid4()),
        project_id=project_id,
        analysis_version=analysis.version,
        requirement_ref=priority.requirement_ref,
        priority_level=priority.priority_level,
        justification=priority.justification,
        version=version,
        is_active=True
    )

    db.add(prio)

    project.current_step = "PRIORITIZE_REQUIREMENTS"
    db.commit()

    return {
        "project_id": project_id,
        "version": version,
        "next_step": "END_REQUIREMENTS_PHASE"
    }
