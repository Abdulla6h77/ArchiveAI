from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routes.obsidian import router as obsidian_router
from app.routes.resources import router as resources_router

app = FastAPI(title="ArchiveAI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


app.include_router(resources_router)
app.include_router(obsidian_router)


@app.get("/health")
def health() -> dict:
    return {"status": "healthy"}
