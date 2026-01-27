from sqlalchemy.orm import Session
from uuid import uuid4
from app_backend.db.models import (
    ProjectDB,
    PurposeDB,
    ScopeDB,
    RequirementDraftDB,
    AnalyzedRequirementDB,
    RequirementPriorityDB
)
from app_backend.core.versioning import (
    get_next_scope_version,
    deactivate_previous_scopes,
    get_next_requirement_version,
    deactivate_previous_requirements,
    get_next_analysis_version,
    deactivate_previous_analysis,
    get_next_priority_version,
    deactivate_previous_priorities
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


def handle_analyze_requirements(project, message, db):
    """
    message esperado:
    descrição + tipo + conflitos/dependências (texto livre)
    """

    draft = (
        db.query(RequirementDraftDB)
        .filter(
            RequirementDraftDB.project_id == project.id,
            RequirementDraftDB.is_active == True
        )
        .first()
    )

    if not draft:
        return False

    deactivate_previous_analysis(db, project.id)
    version = get_next_analysis_version(db, project.id)

    analyzed = AnalyzedRequirementDB(
        id=str(uuid4()),
        project_id=project.id,
        draft_version=draft.version,
        description=message,
        requirement_type="UNCLASSIFIED",
        version=version,
        is_active=True
    )

    db.add(analyzed)
    db.commit()

    return False  # permanece na etapa


def handle_prioritize_requirements(project, message, db):
    """
    message esperado:
    referência do requisito + prioridade + justificativa
    """

    analysis = (
        db.query(AnalyzedRequirementDB)
        .filter(
            AnalyzedRequirementDB.project_id == project.id,
            AnalyzedRequirementDB.is_active == True
        )
        .first()
    )

    if not analysis:
        return False

    deactivate_previous_priorities(db, project.id)
    version = get_next_priority_version(db, project.id)

    prio = RequirementPriorityDB(
        id=str(uuid4()),
        project_id=project.id,
        analysis_version=analysis.version,
        requirement_ref=message,
        priority_level=2,
        version=version,
        is_active=True
    )

    db.add(prio)
    db.commit()

    return False  # continua até confirmação


def confirm_advance_from_analysis(project, db):
    project.current_step = "PRIORITIZE_REQUIREMENTS"
    db.commit()
    return True


def confirm_advance_from_priority(project, db):
    project.current_step = "END_REQUIREMENTS_PHASE"
    db.commit()
    return True
