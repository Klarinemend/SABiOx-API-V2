from fastapi import FastAPI
from db.database import Base, engine
from api import endpoint

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SABiOx API")

app.include_router(endpoint.router, prefix="/project")
