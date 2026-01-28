from fastapi import FastAPI
from app_backend.db.database import Base, engine
from app_backend.api import project, purpose, scope, requirements, chat, analysis, priority

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SABiOx API")

app.include_router(project.router, prefix="/project")
app.include_router(purpose.router, prefix="/purpose")
app.include_router(scope.router, prefix="/scope")
app.include_router(requirements.router, prefix="/requirements")
app.include_router(chat.router, prefix="/chat")
app.include_router(analysis.router, prefix="/analysis")
app.include_router(priority.router, prefix="/priority")