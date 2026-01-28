from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app_backend.db.database import SessionLocal
from app_backend.db.models import ProjectDB
from app_backend.schemas.chat import ChatRequest, ChatResponse
from app_backend.services.tutor import tutor_for_step, tutor_after_step
from app_backend.services.assistant import get_assistant_message

from app_backend.services.chat_actions import (
    handle_create_project,
    handle_define_purpose,
    handle_define_scope,
    handle_elicit_requirements,
    confirm_advance_from_elicitation,

    confirm_analysis_session,     # Etapa 5 -> 6

    handle_add_priority_item,     # Etapa 6 B
    confirm_advance_from_priority,
)

from app_backend.services.chat_session import (
    get_or_create_session,
    append_message,
    set_pending_analysis,
    clear_pending_analysis,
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

    # garante sessão
    session = get_or_create_session(db, project_id)

    # log mensagem do user (se tiver)
    if chat_request.message:
        append_message(db, project_id, role="user", step=step, content=chat_request.message)

    # =========================
    # Etapa 4: confirm encerra elicitação
    # =========================
    if step == "ELICIT_REQUIREMENTS" and chat_request.confirm:
        advanced = confirm_advance_from_elicitation(project, db)

    # =========================
    # Etapa 5: pending_summary + confirm
    # =========================
    elif step == "ANALYZE_REQUIREMENTS":
        if chat_request.message:
            # acumula texto para síntese/registro
            set_pending_analysis(db, session, chat_request.message)

        if chat_request.confirm:
            if not session.pending_analysis_text:
                raise HTTPException(
                    status_code=400,
                    detail="Não há análise pendente. Envie mensagens com sua análise antes de confirmar."
                )
            advanced = confirm_analysis_session(project, session.pending_analysis_text, db)
            clear_pending_analysis(db, session)

    # =========================
    # Etapa 6: confirm encerra priorização
    # =========================
    elif step == "PRIORITIZE_REQUIREMENTS" and chat_request.confirm:
        advanced = confirm_advance_from_priority(project, db)

    # =========================
    # Entrada normal (message) nas outras etapas
    # =========================
    elif chat_request.message:
        if step == "CREATE_PROJECT":
            advanced = handle_create_project(project, chat_request.message, db)

        elif step == "DEFINE_PURPOSE":
            advanced = handle_define_purpose(project, chat_request.message, db)

        elif step == "DEFINE_SCOPE":
            advanced = handle_define_scope(project, chat_request.message, db)

        elif step == "ELICIT_REQUIREMENTS":
            advanced = handle_elicit_requirements(project, chat_request.message, db)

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

    new_step = project.current_step

    # monta mensagem do assistant
    if advanced:
        assistant_message = tutor_after_step(new_step)
    else:
        if new_step == "ANALYZE_REQUIREMENTS":
            assistant_message = (
                tutor_for_step(new_step)
                + ("\n\n(Análise pendente registrada.)" if session.pending_analysis_text else "")
                + "\n\nQuando estiver pronta para registrar oficialmente, envie confirm=true."
            )
        else:
            assistant_message = get_assistant_message(
                step=new_step,
                project=project,
                session=session,
                user_message=chat_request.message
            )

    # log resposta do assistant
    append_message(db, project_id, role="assistant", step=new_step, content=assistant_message)

    return {
        "current_step": new_step,
        "assistant_message": assistant_message,
        "advanced": advanced
    }
