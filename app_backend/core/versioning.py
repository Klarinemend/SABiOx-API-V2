from sqlalchemy.orm import Session
from app_backend.db.models import ScopeDB, RequirementDraftDB, AnalyzedRequirementDB, RequirementPriorityDB

def get_next_scope_version(db: Session, project_id: str) -> int:
    last = (
        db.query(ScopeDB)
        .filter(ScopeDB.project_id == project_id)
        .order_by(ScopeDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_scopes(db: Session, project_id: str):
    db.query(ScopeDB).filter(
        ScopeDB.project_id == project_id,
        ScopeDB.is_active == True
    ).update({"is_active": False})


def get_next_requirement_version(db: Session, project_id: str) -> int:
    last = (
        db.query(RequirementDraftDB)
        .filter(RequirementDraftDB.project_id == project_id)
        .order_by(RequirementDraftDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1

def deactivate_previous_requirements(db: Session, project_id: str):
    db.query(RequirementDraftDB).filter(
        RequirementDraftDB.project_id == project_id,
        RequirementDraftDB.is_active == True
    ).update({"is_active": False})


def get_next_analysis_version(db, project_id):
    last = (
        db.query(AnalyzedRequirementDB)
        .filter(AnalyzedRequirementDB.project_id == project_id)
        .order_by(AnalyzedRequirementDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_analysis(db, project_id):
    db.query(AnalyzedRequirementDB).filter(
        AnalyzedRequirementDB.project_id == project_id,
        AnalyzedRequirementDB.is_active == True
    ).update({"is_active": False})


def get_next_priority_version(db, project_id):
    last = (
        db.query(RequirementPriorityDB)
        .filter(RequirementPriorityDB.project_id == project_id)
        .order_by(RequirementPriorityDB.version.desc())
        .first()
    )
    return 1 if not last else last.version + 1


def deactivate_previous_priorities(db, project_id):
    db.query(RequirementPriorityDB).filter(
        RequirementPriorityDB.project_id == project_id,
        RequirementPriorityDB.is_active == True
    ).update({"is_active": False})
