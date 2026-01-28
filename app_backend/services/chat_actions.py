from sqlalchemy.orm import Session
from uuid import uuid4
from typing import Optional, Tuple

from app_backend.db.models import (
    ProjectDB,
    PurposeDB,
    ScopeDB,
    RequirementDraftDB,

    # Etapa 5 (sessão narrativa)
    RequirementAnalysisSessionDB,

    # Etapa 6 (sessão + itens)
    PrioritizationSessionDB,
    RequirementPriorityDB,
)

from app_backend.core.versioning import (
    # Escopo (Etapa 3)
    get_next_scope_version,
    deactivate_previous_scopes,

    # Drafts (Etapa 4)
    get_next_requirement_draft_version,
    deactivate_previous_requirement_drafts,
    get_active_requirement_draft,

    # Analysis session (Etapa 5)
    get_next_analysis_session_version,
    deactivate_previous_analysis_sessions,
    get_active_analysis_session,

    # Prioritization session (Etapa 6)
    get_next_prioritization_session_version,
    deactivate_previous_prioritization_sessions,
    get_active_prioritization_session,

    # Requirement priorities items (Etapa 6)
    get_next_requirement_priority_version,
    deactivate_previous_requirement_priorities,
)


# ============================================================
# ETAPA 1 — CREATE_PROJECT
# ============================================================

def handle_create_project(project: ProjectDB, message: str, db: Session) -> bool:
    project.name = message.strip()
    project.current_step = "DEFINE_PURPOSE"
    db.commit()
    return True


# ============================================================
# ETAPA 2 — DEFINE_PURPOSE
# (nesta versão do chat: objetivo = texto único)
# ============================================================

def handle_define_purpose(project: ProjectDB, message: str, db: Session) -> bool:
    purpose = PurposeDB(
        project_id=project.id,
        objective=message.strip()
    )
    db.add(purpose)
    project.current_step = "DEFINE_SCOPE"
    db.commit()
    return True


# ============================================================
# ETAPA 3 — DEFINE_SCOPE
# (nesta versão do chat: escopo capturado como texto único)
# ============================================================

def handle_define_scope(project: ProjectDB, message: str, db: Session) -> bool:
    deactivate_previous_scopes(db, project.id)
    version = get_next_scope_version(db, project.id)

    scope = ScopeDB(
        id=str(uuid4()),
        project_id=project.id,
        domain_description=message.strip(),
        in_scope=message.strip(),
        out_scope=None,
        stakeholders=None,
        context=None,
        version=version,
        is_active=True
    )
    db.add(scope)
    project.current_step = "ELICIT_REQUIREMENTS"
    db.commit()
    return True


# ============================================================
# ETAPA 4 — ELICIT_REQUIREMENTS (loop)
# Cada mensagem gera um draft versionado (ativo)
# ============================================================

def handle_elicit_requirements(project: ProjectDB, message: str, db: Session) -> bool:
    deactivate_previous_requirement_drafts(db, project.id)
    version = get_next_requirement_draft_version(db, project.id)

    req = RequirementDraftDB(
        id=str(uuid4()),
        project_id=project.id,
        content=message.strip(),
        version=version,
        is_active=True
    )
    db.add(req)
    db.commit()
    return False  # permanece na etapa


def confirm_advance_from_elicitation(project: ProjectDB, db: Session) -> bool:
    project.current_step = "ANALYZE_REQUIREMENTS"
    db.commit()
    return True


# ============================================================
# ETAPA 5 — ANALYZE_REQUIREMENTS (sessão narrativa, versionada)
# Confirmação salva e avança
# ============================================================

def confirm_analysis_session(project: ProjectDB, analysis_text: str, db: Session) -> bool:
    draft = get_active_requirement_draft(db, project.id)
    if not draft:
        raise RuntimeError("Não há RequirementDraft ativo para analisar (Etapa 4).")

    deactivate_previous_analysis_sessions(db, project.id)
    version = get_next_analysis_session_version(db, project.id)

    analysis_session = RequirementAnalysisSessionDB(
        id=str(uuid4()),
        project_id=project.id,
        analysis_text=analysis_text.strip(),
        analyzed_requirements_version=draft.version,  # amarra ao draft ativo (MVP)
        version=version,
        is_active=True
    )

    db.add(analysis_session)
    project.current_step = "PRIORITIZE_REQUIREMENTS"
    db.commit()
    return True


# ============================================================
# ETAPA 6 — PRIORITIZE_REQUIREMENTS (B incremental)
# - existe uma PrioritizationSession ativa
# - várias linhas RequirementPriority ativas, todas ligadas à sessão
# ============================================================

def parse_priority_message(message: str) -> Tuple[str, int, Optional[str]]:
    """
    Formato:
      "REQ: <referencia> | PRIORITY: <1-3> | JUST: <texto opcional>"
    """
    parts = [p.strip() for p in message.split("|")]
    data = {}
    for p in parts:
        if ":" not in p:
            continue
        k, v = p.split(":", 1)
        data[k.strip().lower()] = v.strip()

    req = data.get("req") or data.get("requirement") or data.get("r")
    prio = data.get("priority") or data.get("p")
    just = data.get("just") or data.get("justification") or data.get("j")

    if not req or not prio:
        raise ValueError("Use: REQ: <ref> | PRIORITY: <1-3> | JUST: <opcional>")

    try:
        prio_int = int(prio)
    except ValueError:
        raise ValueError("PRIORITY deve ser um inteiro (1, 2 ou 3).")

    if prio_int not in (1, 2, 3):
        raise ValueError("PRIORITY deve ser 1 (baixa), 2 (média) ou 3 (alta).")

    return req, prio_int, just


def _get_or_start_prioritization_session(db: Session, project: ProjectDB) -> PrioritizationSessionDB:
    analysis = get_active_analysis_session(db, project.id)
    if not analysis:
        raise RuntimeError("Nenhuma análise ativa encontrada (Etapa 5).")

    session = get_active_prioritization_session(db, project.id)
    if session:
        return session

    # inicia nova sessão => desativa sessões anteriores e prioridades anteriores
    deactivate_previous_prioritization_sessions(db, project.id)
    deactivate_previous_requirement_priorities(db, project.id)

    version = get_next_prioritization_session_version(db, project.id)

    session = PrioritizationSessionDB(
        id=str(uuid4()),
        project_id=project.id,
        analysis_session_version=analysis.version,
        method_used=None,
        rationale=None,
        version=version,
        is_active=True
    )
    db.add(session)
    db.commit()
    return session


def handle_add_priority_item(project: ProjectDB, message: str, db: Session) -> bool:
    session = _get_or_start_prioritization_session(db, project)
    req_ref, prio_level, just = parse_priority_message(message)

    # UPSERT: se já existe esse requisito nessa sessão ativa, atualiza ao invés de duplicar
    existing = (
        db.query(RequirementPriorityDB)
        .filter(
            RequirementPriorityDB.project_id == project.id,
            RequirementPriorityDB.prioritization_session_id == session.id,
            RequirementPriorityDB.is_active == True,
            RequirementPriorityDB.requirement_ref == req_ref
        )
        .first()
    )

    if existing:
        existing.priority_level = prio_level
        existing.justification = (just.strip() if just else None)
        db.commit()
        return False

    item_version = get_next_requirement_priority_version(db, project.id)

    prio = RequirementPriorityDB(
        id=str(uuid4()),
        project_id=project.id,
        prioritization_session_id=session.id,
        requirement_ref=req_ref,
        priority_level=prio_level,
        justification=(just.strip() if just else None),
        version=item_version,
        is_active=True
    )
    db.add(prio)
    db.commit()
    return False  # permanece até confirmação


def confirm_advance_from_priority(project: ProjectDB, db: Session) -> bool:
    project.current_step = "END_REQUIREMENTS_PHASE"
    db.commit()
    return True


def confirm_project_name(project: ProjectDB, name: str, db: Session) -> bool:
    project.name = name.strip()
    project.current_step = "DEFINE_PURPOSE"
    db.commit()
    return True

def confirm_purpose(project: ProjectDB, purpose_text: str, db: Session) -> bool:
    purpose = PurposeDB(project_id=project.id, objective=purpose_text.strip())
    db.add(purpose)
    project.current_step = "DEFINE_SCOPE"
    db.commit()
    return True

def confirm_scope(project: ProjectDB, scope_text: str, db: Session) -> bool:
    # igual ao handle_define_scope, só que usa scope_text
    scope = ScopeDB(
        project_id=project.id,
        domain_description=scope_text.strip(),
        in_scope="",
        out_scope=None,
        stakeholders=None,
        context=None,
        version=1,
        is_active=True
    )
    db.add(scope)
    project.current_step = "DEFINE_REQUIREMENTS"
    db.commit()
    return True
