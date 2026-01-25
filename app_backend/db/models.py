from sqlalchemy import Column, String, Text, ForeignKey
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
