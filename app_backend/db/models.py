from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, ForeignKey
from datetime import datetime
from app_backend.db.database import Base

class ProjectDB(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    current_step = Column(String, nullable=False)


class PurposeDB(Base):
    __tablename__ = "purposes"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    objective = Column(Text, nullable=False)
    motivation = Column(Text, nullable=True)
    intended_use = Column(Text, nullable=True)
    
    
class ScopeDB(Base):
    __tablename__ = "scopes"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    domain_description = Column(Text, nullable=False)
    in_scope = Column(Text, nullable=False)
    out_scope = Column(Text, nullable=True)
    stakeholders = Column(Text, nullable=True)
    context = Column(Text, nullable=True)

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class RequirementDraftDB(Base):
    __tablename__ = "requirement_drafts"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    content = Column(Text, nullable=False)

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


