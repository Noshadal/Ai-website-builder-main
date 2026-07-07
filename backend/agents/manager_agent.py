"""Agent 1 — Manager Agent (the orchestrator / brain).

The user only ever communicates with this agent. It breaks the request into
sub-tasks, runs every agent in order, monitors progress, handles failures,
collects outputs, and produces the final project package.
"""
from __future__ import annotations

from typing import List

from agents.base_agent import AgentContext
from agents.registry import build_pipeline
from models.schemas import AgentState, JobState, JobStatus
from services.job_store import JobStore
from utils.logger import get_logger

logger = get_logger("agent.manager")


class ManagerAgent:
    """Coordinates the full multi-agent pipeline for a single job."""

    key = "manager"
    name = "Manager Agent"
    description = "Coordinates all agents and assembles the final project."

    def __init__(self, store: JobStore) -> None:
        self.store = store
        self.pipeline = build_pipeline()

    def agent_states(self) -> List[AgentState]:
        """Initial dashboard state for every agent (manager + pipeline)."""
        states = [
            AgentState(key=self.key, name=self.name, description=self.description)
        ]
        states += [
            AgentState(key=a.key, name=a.name, description=a.description)
            for a in self.pipeline
        ]
        return states

    async def run(self, job: JobState) -> None:
        """Execute the whole pipeline, updating job state throughout."""
        store = self.store
        await store.set_status(job.job_id, JobStatus.RUNNING)
        await store.update_agent(job.job_id, self.key, status="running", progress=10)
        await store.add_log(
            job.job_id,
            f"Manager received request: '{job.prompt}'. Breaking into "
            f"{len(self.pipeline)} sub-tasks.",
            agent=self.key,
        )

        ctx = AgentContext(job_id=job.job_id, prompt=job.prompt, store=store)

        try:
            for index, agent in enumerate(self.pipeline, start=1):
                await store.add_log(
                    job.job_id,
                    f"Dispatching sub-task {index}/{len(self.pipeline)}: {agent.name}.",
                    agent=self.key,
                )
                await store.update_agent(
                    job.job_id,
                    self.key,
                    progress=int(10 + (index - 1) / len(self.pipeline) * 80),
                )
                await agent.run(ctx)  # raises on failure

            organizer_output = ctx.outputs.get("organizer", {})
            summary = {
                "project_name": organizer_output.get("project_name"),
                "files": organizer_output.get("files", []),
                "site_name": (ctx.outputs.get("content") or {}).get("site_name"),
            }

            await store.update_agent(
                job.job_id, self.key, status="completed", progress=100
            )
            await store.add_log(
                job.job_id,
                "All agents finished. Project package is ready for download.",
                agent=self.key,
            )
            await store.set_status(
                job.job_id,
                JobStatus.COMPLETED,
                download_ready=True,
                result_summary=summary,
            )
        except Exception as exc:  # noqa: BLE001 - top-level failure handling
            await store.update_agent(
                job.job_id, self.key, status="failed", error=str(exc)
            )
            await store.add_log(
                job.job_id,
                f"Pipeline halted due to failure: {exc}",
                agent=self.key,
                level="error",
            )
            await store.set_status(job.job_id, JobStatus.FAILED, error=str(exc))
