from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import uuid4

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB
from app_backend.schemas.project import ProjectCreate, ProjectResponse

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/create", response_model=ProjectResponse)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    project_db = ProjectDB(
        id=str(uuid4()),
        name=project.name,
        description=project.description,
        current_step="CREATE_PROJECT"
    )

    db.add(project_db)
    db.commit()

    return {
        "project_id": project_db.id,
        "current_step": project_db.current_step
    }
