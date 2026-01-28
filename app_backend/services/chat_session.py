from sqlalchemy.orm import Session
from uuid import uuid4
from datetime import datetime, timezone
from app_backend.db.models import ChatSessionDB, ChatMessageDB

def get_or_create_session(db: Session, project_id: str) -> ChatSessionDB:
    s = db.query(ChatSessionDB).filter(ChatSessionDB.project_id == project_id).first()
    if s:
        return s
    s = ChatSessionDB(id=str(uuid4()), project_id=project_id)
    db.add(s); db.commit()
    return s

def append_message(db: Session, project_id: str, role: str, step: str, content: str) -> None:
    msg = ChatMessageDB(
        id=str(uuid4()),
        project_id=project_id,
        role=role,
        step=step,
        content=content
    )
    db.add(msg); db.commit()

def _append_text(existing: str | None, new_text: str) -> str:
    new_text = (new_text or "").strip()
    if not new_text:
        return existing or ""
    if existing:
        return existing + "\n\n" + new_text
    return new_text

def set_pending(db: Session, session: ChatSessionDB, field: str, text: str) -> None:
    val = getattr(session, field, None)
    setattr(session, field, _append_text(val, text))
    session.updated_at = datetime.now(timezone.utc)
    db.commit()

def clear_pending(db: Session, session: ChatSessionDB, field: str) -> None:
    setattr(session, field, None)
    session.updated_at = datetime.now(timezone.utc)
    db.commit()

# =========================
# Helpers específicos da Etapa 5 (ANALYZE_REQUIREMENTS)
# =========================

def set_pending_analysis(db, session, text: str):
    """
    Acumula texto da análise de requisitos (Etapa 5)
    """
    if session.pending_analysis_text:
        session.pending_analysis_text += "\n\n" + text
    else:
        session.pending_analysis_text = text

    db.commit()


def clear_pending_analysis(db, session):
    """
    Limpa a análise pendente após confirmação
    """
    session.pending_analysis_text = None
    db.commit()
