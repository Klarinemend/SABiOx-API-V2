from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB, ScopeDB
from app_backend.schemas.scope import ScopeCreate, ScopeResponse
from app_backend.core.state import can_execute_step
from app_backend.core.versioning import (
    get_next_scope_version,
    deactivate_previous_scopes
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=ScopeResponse)
def define_scope(
    project_id: str,
    scope: ScopeCreate,
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    if not can_execute_step(project.current_step, "DEFINE_PURPOSE"):
        raise HTTPException(
            status_code=400,
            detail="Etapa inválida para definição de escopo"
        )

    deactivate_previous_scopes(db, project_id)

    version = get_next_scope_version(db, project_id)

    scope_db = ScopeDB(
        id=str(uuid4()),
        project_id=project_id,
        domain_description=scope.domain_description,
        in_scope=scope.in_scope,
        out_scope=scope.out_scope,
        stakeholders=scope.stakeholders,
        context=scope.context,
        version=version,
        is_active=True
    )

    db.add(scope_db)

    project.current_step = "DEFINE_SCOPE"
    db.commit()

    return {
        "project_id": project_id,
        "version": version,
        "next_step": "ELICIT_REQUIREMENTS"
    }
