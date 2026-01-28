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

    confirm_advance_from_elicitation,

    confirm_analysis_session,     # ✅ Etapa 5: grava sessão e avança

    handle_add_priority_item,     # ✅ Etapa 6 (B incremental)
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
def chat(project_id: str, chat_request: ChatRequest, db: Session = Depends(get_db)):
    project = db.query(ProjectDB).filter(ProjectDB.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    step = project.current_step
    advanced = False

    # ============================================================
    # CONFIRM (fora do if message) — isso corrige seu bug anterior
    # ============================================================

    # Etapa 4 -> 5
    if step == "ELICIT_REQUIREMENTS" and chat_request.confirm:
        advanced = confirm_advance_from_elicitation(project, db)

    # Etapa 5 -> 6 (confirm grava sessão)
    elif step == "ANALYZE_REQUIREMENTS" and chat_request.confirm:
        if not chat_request.message:
            raise HTTPException(
                status_code=400,
                detail="Para confirmar a análise, envie também message com a síntese da análise."
            )
        advanced = confirm_analysis_session(project, chat_request.message, db)

    # Etapa 6 -> fim
    elif step == "PRIORITIZE_REQUIREMENTS" and chat_request.confirm:
        advanced = confirm_advance_from_priority(project, db)

    # ============================================================
    # Entrada normal (message)
    # ============================================================
    elif chat_request.message:
        if step == "CREATE_PROJECT":
            advanced = handle_create_project(project, chat_request.message, db)

        elif step == "DEFINE_PURPOSE":
            advanced = handle_define_purpose(project, chat_request.message, db)

        elif step == "DEFINE_SCOPE":
            advanced = handle_define_scope(project, chat_request.message, db)

        elif step == "ELICIT_REQUIREMENTS":
            # loop: grava draft versionado e não avança
            advanced = handle_elicit_requirements(project, chat_request.message, db)

        elif step == "ANALYZE_REQUIREMENTS":
            # sem ChatSession: não persiste ainda, só guia
            # (o persist é no confirm_analysis_session)
            advanced = False

        elif step == "PRIORITIZE_REQUIREMENTS":
            try:
                handle_add_priority_item(project, chat_request.message, db)
            except ValueError as e:
                raise HTTPException(
                    status_code=400,
                    detail=str(e) + " | Exemplo: REQ: Agenda | PRIORITY: 3 | JUST: operação diária"
                )
            except RuntimeError as e:
                raise HTTPException(status_code=400, detail=str(e))
            advanced = False

    # ============================================================
    # Resposta final
    # ============================================================
    new_step = project.current_step

    if advanced:
        assistant_message = tutor_after_step(new_step)
    else:
        # mensagens extra de orientação em pontos “sensíveis”
        if new_step == "ANALYZE_REQUIREMENTS" and chat_request.message and not chat_request.confirm:
            assistant_message = (
                "Recebi sua síntese de análise.\n\n"
                "Se estiver pronta para registrar e avançar para priorização, envie confirm=true."
            )
        else:
            assistant_message = tutor_for_step(new_step)

    return {
        "current_step": new_step,
        "assistant_message": assistant_message,
        "advanced": advanced
    }
