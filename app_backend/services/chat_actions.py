from sqlalchemy.orm import Session
from uuid import uuid4
from app_backend.db.models import (
    ProjectDB,
    PurposeDB,
    ScopeDB,
    RequirementDraftDB
)
from app_backend.core.versioning import (
    get_next_scope_version,
    deactivate_previous_scopes,
    get_next_requirement_version,
    deactivate_previous_requirements
)

def handle_create_project(project: ProjectDB, message: str, db: Session):
    project.name = message.strip()
    project.current_step = "DEFINE_PURPOSE"
    db.commit()
    return True


def handle_define_purpose(project: ProjectDB, message: str, db: Session):
    purpose = PurposeDB(
        project_id=project.id,
        objective=message
    )
    db.add(purpose)
    project.current_step = "DEFINE_SCOPE"
    db.commit()
    return True


def handle_define_scope(project: ProjectDB, message: str, db: Session):
    deactivate_previous_scopes(db, project.id)
    version = get_next_scope_version(db, project.id)
    #nesta versão do chat, escopo é capturado como texto único
    scope = ScopeDB(
        id=str(uuid4()),
        project_id=project.id,
        domain_description=message,
        in_scope=message,
        version=version,
        is_active=True
    )
    db.add(scope)
    project.current_step = "ELICIT_REQUIREMENTS"
    db.commit()
    return True

"""  """
def handle_elicit_requirements(project: ProjectDB, message: str, db: Session):
    deactivate_previous_requirements(db, project.id)
    version = get_next_requirement_version(db, project.id)

    req = RequirementDraftDB(
        id=str(uuid4()),
        project_id=project.id,
        content=message,
        version=version,
        is_active=True
    )
    db.add(req)
    project.current_step = "ELICIT_REQUIREMENTS"
    db.commit()
    return False  # permanece na etapa
