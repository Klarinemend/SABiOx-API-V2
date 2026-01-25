from fastapi import FastAPI
from app_backend.db.database import Base, engine
from app_backend.api import project, purpose

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SABiOx API")

app.include_router(project.router, prefix="/project")
app.include_router(purpose.router, prefix="/purpose")
