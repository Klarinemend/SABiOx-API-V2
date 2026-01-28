from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import (
    ProjectDB,
    PrioritizationSessionDB,
    RequirementPriorityDB,
)

from app_backend.schemas.priority import RequirementPriorityCreate, RequirementPriorityResponse
from app_backend.core.state import can_execute_step
from app_backend.core.versioning import (
    get_active_analysis_session,
    get_active_prioritization_session,
    deactivate_previous_prioritization_sessions,
    get_next_prioritization_session_version,
    deactivate_previous_requirement_priorities,
    get_next_requirement_priority_version,
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=RequirementPriorityResponse)
def prioritize_requirements(project_id: str, payload: RequirementPriorityCreate, db: Session = Depends(get_db)):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    if not can_execute_step(project.current_step, "PRIORITIZE_REQUIREMENTS"):
        raise HTTPException(status_code=400, detail="Etapa inválida para priorização")

    analysis = get_active_analysis_session(db, project_id)
    if not analysis:
        raise HTTPException(status_code=400, detail="Nenhuma análise ativa encontrada (Etapa 5).")

    session = get_active_prioritization_session(db, project_id)
    if not session:
        # nova sessão => desativa anteriores e prioridades anteriores
        deactivate_previous_prioritization_sessions(db, project_id)
        deactivate_previous_requirement_priorities(db, project_id)

        v = get_next_prioritization_session_version(db, project_id)
        session = PrioritizationSessionDB(
            id=str(uuid4()),
            project_id=project_id,
            analysis_session_version=analysis.version,
            rationale=None,
            method_used=None,
            version=v,
            is_active=True
        )
        db.add(session)
        db.commit()

    # UPSERT por requirement_ref na sessão ativa
    existing = (
        db.query(RequirementPriorityDB)
        .filter(
            RequirementPriorityDB.project_id == project_id,
            RequirementPriorityDB.prioritization_session_id == session.id,
            RequirementPriorityDB.is_active == True,
            RequirementPriorityDB.requirement_ref == payload.requirement_ref
        )
        .first()
    )

    if existing:
        existing.priority_level = payload.priority_level
        existing.justification = payload.justification
        db.commit()
        return {"project_id": project_id, "version": existing.version, "next_step": "END_REQUIREMENTS_PHASE"}

    item_version = get_next_requirement_priority_version(db, project_id)

    prio = RequirementPriorityDB(
        id=str(uuid4()),
        project_id=project_id,
        prioritization_session_id=session.id,
        requirement_ref=payload.requirement_ref,
        priority_level=payload.priority_level,
        justification=payload.justification,
        version=item_version,
        is_active=True
    )
    db.add(prio)
    db.commit()

    return {"project_id": project_id, "version": item_version, "next_step": "END_REQUIREMENTS_PHASE"}
