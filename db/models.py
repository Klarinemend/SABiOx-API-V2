from sqlalchemy import Column, String, Text
from db.database import Base

class ProjectDB(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    current_step = Column(String, nullable=False)
