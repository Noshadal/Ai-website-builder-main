"""In-memory job store with async-safe access.

For production you would swap this for Redis/Postgres, but the interface keeps
the rest of the app decoupled from the storage backend.
"""
from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Dict, List, Optional

from models.schemas import (
    AgentState,
    AgentStatus,
    JobState,
    JobStatus,
    LogEntry,
)
from utils.logger import get_logger

logger = get_logger("services.job_store")


class JobStore:
    """Thread/async-safe store for job state."""

    def __init__(self) -> None:
        self._jobs: Dict[str, JobState] = {}
        self._lock = asyncio.Lock()

    async def create(self, job: JobState) -> None:
        async with self._lock:
            self._jobs[job.job_id] = job

    async def get(self, job_id: str) -> Optional[JobState]:
        async with self._lock:
            return self._jobs.get(job_id)

    async def list(self) -> List[JobState]:
        async with self._lock:
            return sorted(
                self._jobs.values(), key=lambda j: j.created_at, reverse=True
            )

    async def add_log(
        self, job_id: str, message: str, *, agent: str = "system", level: str = "info"
    ) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if job:
                job.logs.append(LogEntry(agent=agent, level=level, message=message))
        if level == "error":
            logger.error("[%s] %s", agent, message)
        else:
            logger.info("[%s] %s", agent, message)

    async def update_agent(
        self,
        job_id: str,
        agent_key: str,
        *,
        status: Optional[AgentStatus] = None,
        progress: Optional[int] = None,
        error: Optional[str] = None,
    ) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            for agent in job.agents:
                if agent.key == agent_key:
                    if status is not None:
                        agent.status = status
                        if status == AgentStatus.RUNNING and not agent.started_at:
                            agent.started_at = datetime.utcnow()
                        if status in (AgentStatus.COMPLETED, AgentStatus.FAILED):
                            agent.finished_at = datetime.utcnow()
                    if progress is not None:
                        agent.progress = max(0, min(100, progress))
                    if error is not None:
                        agent.error = error
                    break
            self._recompute_progress(job)

    async def set_status(
        self,
        job_id: str,
        status: JobStatus,
        *,
        error: Optional[str] = None,
        download_ready: Optional[bool] = None,
        result_summary: Optional[dict] = None,
    ) -> None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                return
            job.status = status
            if error is not None:
                job.error = error
            if download_ready is not None:
                job.download_ready = download_ready
            if result_summary is not None:
                job.result_summary = result_summary
            if status in (JobStatus.COMPLETED, JobStatus.FAILED):
                job.finished_at = datetime.utcnow()
            self._recompute_progress(job)

    @staticmethod
    def _recompute_progress(job: JobState) -> None:
        if not job.agents:
            return
        total = sum(a.progress for a in job.agents)
        job.progress = int(total / len(job.agents))


# Shared singleton
_store: Optional[JobStore] = None


def get_job_store() -> JobStore:
    global _store
    if _store is None:
        _store = JobStore()
    return _store
