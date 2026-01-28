from sqlalchemy.orm import Session
from app_backend.db.models import (
    ScopeDB,
    RequirementDraftDB,
    AnalyzedRequirementDB,
    RequirementAnalysisSessionDB,
    PrioritizationSessionDB,
    RequirementPriorityDB
)


# ============================================================================
# ETAPA 3: ESCOPO
# ============================================================================

def get_next_scope_version(db: Session, project_id: str) -> int:
    """Obtém próxima versão de escopo"""
    last = (
        db.query(ScopeDB)
        .filter(ScopeDB.project_id == project_id)
        .order_by(ScopeDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_scopes(db: Session, project_id: str):
    """Desativa escopos anteriores"""
    db.query(ScopeDB).filter(
        ScopeDB.project_id == project_id,
        ScopeDB.is_active == True
    ).update({"is_active": False})


# ============================================================================
# ETAPA 4: LEVANTAMENTO DE REQUISITOS
# ============================================================================

def get_next_requirement_draft_version(db: Session, project_id: str) -> int:
    """Obtém próxima versão de rascunho de requisitos"""
    last = (
        db.query(RequirementDraftDB)
        .filter(RequirementDraftDB.project_id == project_id)
        .order_by(RequirementDraftDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_requirement_drafts(db: Session, project_id: str):
    """Desativa rascunhos de requisitos anteriores"""
    db.query(RequirementDraftDB).filter(
        RequirementDraftDB.project_id == project_id,
        RequirementDraftDB.is_active == True
    ).update({"is_active": False})


# ============================================================================
# ETAPA 5: ANÁLISE DE REQUISITOS
# ============================================================================

def get_next_analyzed_requirement_version(db: Session, project_id: str) -> int:
    """
    Obtém próxima versão de requisitos analisados (análise estruturada/granular).
    Usado para AnalyzedRequirementDB.
    """
    last = (
        db.query(AnalyzedRequirementDB)
        .filter(AnalyzedRequirementDB.project_id == project_id)
        .order_by(AnalyzedRequirementDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_analyzed_requirements(db: Session, project_id: str):
    """Desativa requisitos analisados anteriores (análise estruturada)"""
    db.query(AnalyzedRequirementDB).filter(
        AnalyzedRequirementDB.project_id == project_id,
        AnalyzedRequirementDB.is_active == True
    ).update({"is_active": False})


def get_next_analysis_session_version(db: Session, project_id: str) -> int:
    """
    Obtém próxima versão de sessão de análise (síntese narrativa).
    Usado para RequirementAnalysisSessionDB.
    """
    last = (
        db.query(RequirementAnalysisSessionDB)
        .filter(RequirementAnalysisSessionDB.project_id == project_id)
        .order_by(RequirementAnalysisSessionDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_analysis_sessions(db: Session, project_id: str):
    """Desativa sessões de análise anteriores (síntese narrativa)"""
    db.query(RequirementAnalysisSessionDB).filter(
        RequirementAnalysisSessionDB.project_id == project_id,
        RequirementAnalysisSessionDB.is_active == True
    ).update({"is_active": False})


# ============================================================================
# ETAPA 6: PRIORIZAÇÃO DE REQUISITOS
# ============================================================================

def get_next_prioritization_session_version(db: Session, project_id: str) -> int:
    """
    Obtém próxima versão de sessão de priorização (contexto geral).
    Usado para PrioritizationSessionDB.
    """
    last = (
        db.query(PrioritizationSessionDB)
        .filter(PrioritizationSessionDB.project_id == project_id)
        .order_by(PrioritizationSessionDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_prioritization_sessions(db: Session, project_id: str):
    """Desativa sessões de priorização anteriores"""
    db.query(PrioritizationSessionDB).filter(
        PrioritizationSessionDB.project_id == project_id,
        PrioritizationSessionDB.is_active == True
    ).update({"is_active": False})


def get_next_requirement_priority_version(db: Session, project_id: str) -> int:
    """
    Obtém próxima versão de prioridade de requisitos (granular).
    Usado para RequirementPriorityDB.
    """
    last = (
        db.query(RequirementPriorityDB)
        .filter(RequirementPriorityDB.project_id == project_id)
        .order_by(RequirementPriorityDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_requirement_priorities(db: Session, project_id: str):
    """Desativa prioridades de requisitos anteriores"""
    db.query(RequirementPriorityDB).filter(
        RequirementPriorityDB.project_id == project_id,
        RequirementPriorityDB.is_active == True
    ).update({"is_active": False})


# ============================================================================
# UTILITÁRIOS
# ============================================================================

def get_active_analysis_session(db: Session, project_id: str):
    """Retorna a sessão de análise ativa"""
    return (
        db.query(RequirementAnalysisSessionDB)
        .filter(
            RequirementAnalysisSessionDB.project_id == project_id,
            RequirementAnalysisSessionDB.is_active == True
        )
        .first()
    )


def get_active_prioritization_session(db: Session, project_id: str):
    """Retorna a sessão de priorização ativa"""
    return (
        db.query(PrioritizationSessionDB)
        .filter(
            PrioritizationSessionDB.project_id == project_id,
            PrioritizationSessionDB.is_active == True
        )
        .first()
    )


def get_active_requirement_draft(db: Session, project_id: str):
    """Retorna o rascunho de requisitos ativo"""
    return (
        db.query(RequirementDraftDB)
        .filter(
            RequirementDraftDB.project_id == project_id,
            RequirementDraftDB.is_active == True
        )
        .first()
    )