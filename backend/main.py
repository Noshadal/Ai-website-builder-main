"""FastAPI application entrypoint for the Multi-Agent AI Website Builder.

Run locally:
    pip install -r requirements.txt
    uvicorn main:app --reload
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import get_settings
from routes.projects import router as projects_router
from services.groq_service import get_groq_service
from utils.logger import configure_logging, get_logger

configure_logging()
logger = get_logger("main")
settings = get_settings()

app = FastAPI(
    title="Multi-Agent AI Website Builder",
    description="Five coordinated AI agents that turn one prompt into a full website plan.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects_router)


@app.on_event("startup")
async def _startup() -> None:
    if not get_groq_service().configured:
        logger.warning(
            "GROQ_API_KEY is NOT configured. Set it in backend/.env before generating."
        )
    else:
        logger.info("Groq configured with model '%s'.", settings.groq_model)


@app.get("/api/health", tags=["system"])
async def health() -> dict:
    """Health check + whether the server has a Groq key configured."""
    return {
        "status": "ok",
        "groq_configured": get_groq_service().configured,
        "model": settings.groq_model,
    }


@app.get("/", tags=["system"])
async def root() -> dict:
    return {"name": "Multi-Agent AI Website Builder API", "docs": "/docs"}
