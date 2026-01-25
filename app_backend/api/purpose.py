from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB, PurposeDB
from app_backend.schemas.purpose import PurposeCreate, PurposeResponse
from app_backend.core.state import can_execute_step

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=PurposeResponse)
def define_purpose(
    project_id: str,
    purpose: PurposeCreate,
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    if not can_execute_step(project.current_step, "CREATE_PROJECT"):
        raise HTTPException(
            status_code=400,
            detail="Etapa inválida para definição de propósito"
        )

    purpose_db = PurposeDB(
        id=str(uuid4()),
        project_id=project_id,
        objective=purpose.objective,
        motivation=purpose.motivation,
        intended_use=purpose.intended_use
    )

    db.add(purpose_db)

    project.current_step = "DEFINE_PURPOSE"
    db.commit()

    return {
        "project_id": project_id,
        "next_step": "DEFINE_SCOPE"
    }
