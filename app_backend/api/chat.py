from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB
from app_backend.schemas.chat import ChatRequest, ChatResponse
from app_backend.services.tutor import tutor_for_step, tutor_after_step
from app_backend.services.chat_actions import (
    handle_create_project,
    handle_define_purpose,
    handle_define_scope,
    handle_elicit_requirements,
    handle_analyze_requirements,
    handle_prioritize_requirements,
    confirm_advance_from_analysis,
    confirm_advance_from_priority
)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{project_id}", response_model=ChatResponse)
def chat(
    project_id: str,
    chat_request: ChatRequest,
    db: Session = Depends(get_db)
):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    step = project.current_step

    advanced = False

    if chat_request.message:
        if step == "CREATE_PROJECT":
            advanced = handle_create_project(project, chat_request.message, db)

        elif step == "DEFINE_PURPOSE":
            advanced = handle_define_purpose(project, chat_request.message, db)

        elif step == "DEFINE_SCOPE":
            advanced = handle_define_scope(project, chat_request.message, db)

        elif step == "ELICIT_REQUIREMENTS":
            advanced = handle_elicit_requirements(project, chat_request.message, db)
            
        elif step == "ANALYZE_REQUIREMENTS":
            if chat_request.confirm:
                advanced = confirm_advance_from_analysis(project, db)
            elif chat_request.message:
                advanced = handle_analyze_requirements(project, chat_request.message, db)

        elif step == "PRIORITIZE_REQUIREMENTS":
            if chat_request.confirm:
                advanced = confirm_advance_from_priority(project, db)
            elif chat_request.message:
                advanced = handle_prioritize_requirements(project, chat_request.message, db)


    new_step = project.current_step
    assistant_message = (
        tutor_after_step(new_step) if advanced else tutor_for_step(new_step)
    )

    return {
        "current_step": new_step,
        "assistant_message": assistant_message,
        "step_advanced": advanced
    }
    
    
    