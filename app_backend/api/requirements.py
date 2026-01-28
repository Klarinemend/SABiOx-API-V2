from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB, RequirementDraftDB
from app_backend.schemas.requirements import (
    RequirementDraftCreate,
    RequirementDraftResponse
)
from app_backend.core.state import can_execute_step
from app_backend.core.versioning import (
    get_next_requirement_draft_version,
    deactivate_previous_requirement_drafts
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=RequirementDraftResponse)
def elicit_requirements(
    project_id: str,
    draft: RequirementDraftCreate,
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    if not can_execute_step(project.current_step, "DEFINE_SCOPE"):
        raise HTTPException(
            status_code=400,
            detail="Etapa inválida para elicitação de requisitos"
        )

    deactivate_previous_requirement_drafts(db, project_id)

    version = get_next_requirement_draft_version(db, project_id)

    req_db = RequirementDraftDB(
        id=str(uuid4()),
        project_id=project_id,
        content=draft.content,
        version=version,
        is_active=True
    )

    db.add(req_db)

    project.current_step = "ELICIT_REQUIREMENTS"
    db.commit()

    return {
        "project_id": project_id,
        "version": version,
        "next_step": "ANALYZE_REQUIREMENTS"
    }
