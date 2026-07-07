"""Project generation API routes.

Flow:
  POST /api/projects            -> create a job, run the pipeline in background
  GET  /api/projects            -> list all jobs (history)
  GET  /api/projects/{id}       -> live status (agents, progress, logs)
  GET  /api/projects/{id}/download -> download the packaged project as a zip
"""
from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import Response

from agents.manager_agent import ManagerAgent
from config.settings import get_settings
from models.schemas import (
    GenerateRequest,
    JobCreatedResponse,
    JobState,
    JobStatus,
)
from services.groq_service import get_groq_service
from services.job_store import get_job_store
from utils.file_utils import zip_directory
from utils.logger import get_logger

router = APIRouter(prefix="/api/projects", tags=["projects"])
logger = get_logger("routes.projects")


async def _run_pipeline(job_id: str) -> None:
    """Background entrypoint that runs the manager for a job."""
    store = get_job_store()
    job = await store.get(job_id)
    if not job:
        return
    manager = ManagerAgent(store)
    await manager.run(job)


@router.post("", response_model=JobCreatedResponse, status_code=202)
async def create_project(
    payload: GenerateRequest, background_tasks: BackgroundTasks
) -> JobCreatedResponse:
    """Accept a single prompt and kick off the multi-agent pipeline."""
    if not get_groq_service().configured:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured on the server. Add it to backend/.env",
        )

    store = get_job_store()
    manager = ManagerAgent(store)

    job_id = uuid.uuid4().hex[:12]
    job = JobState(
        job_id=job_id,
        prompt=payload.prompt.strip(),
        agents=manager.agent_states(),
    )
    await store.create(job)
    await store.add_log(job_id, "Job queued.", agent="manager")

    background_tasks.add_task(_run_pipeline, job_id)
    return JobCreatedResponse(job_id=job_id, status=JobStatus.QUEUED)


@router.get("", response_model=list[JobState])
async def list_projects() -> list[JobState]:
    """Return all jobs, newest first (project history)."""
    return await get_job_store().list()


@router.get("/{job_id}", response_model=JobState)
async def get_project(job_id: str) -> JobState:
    """Return the live state of a single job for polling."""
    job = await get_job_store().get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/{job_id}/download")
async def download_project(job_id: str) -> Response:
    """Return the generated project packaged as a zip archive."""
    job = await get_job_store().get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.COMPLETED or not job.download_ready:
        raise HTTPException(status_code=409, detail="Project is not ready yet")

    settings = get_settings()
    job_dir = Path(settings.output_dir) / job_id
    project_dirs = [p for p in job_dir.iterdir() if p.is_dir()] if job_dir.exists() else []
    if not project_dirs:
        raise HTTPException(status_code=404, detail="Generated files not found")

    source = project_dirs[0]
    data = zip_directory(source)
    filename = f"{source.name}.zip"
    return Response(
        content=data,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
