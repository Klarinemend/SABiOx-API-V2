from sqlalchemy.orm import Session
from app_backend.db.models import ScopeDB, RequirementDraftDB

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
