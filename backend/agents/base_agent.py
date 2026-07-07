"""Base agent abstraction enabling unlimited pluggable agents.

To add a NEW agent later:
    1. Subclass ``BaseAgent`` and implement ``execute``.
    2. Register it in ``agents/registry.py`` (append to ``AGENT_PIPELINE``).

No existing agent code needs to change — the manager iterates the registry.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict

from models.schemas import AgentStatus
from services.job_store import JobStore
from utils.logger import get_logger


@dataclass
class AgentContext:
    """Shared state passed through the agent pipeline."""

    job_id: str
    prompt: str
    store: JobStore
    # Accumulated outputs keyed by agent key; downstream agents read from here.
    outputs: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Contract every agent must fulfill."""

    #: Stable machine key, e.g. "content"
    key: str = "base"
    #: Human-friendly name shown in the dashboard.
    name: str = "Base Agent"
    #: Short description shown on the agent card.
    description: str = ""

    def __init__(self) -> None:
        self.logger = get_logger(f"agent.{self.key}")

    async def run(self, ctx: AgentContext) -> Any:
        """Wrap ``execute`` with status tracking, logging, and error handling."""
        store = ctx.store
        await store.update_agent(ctx.job_id, self.key, status=AgentStatus.RUNNING, progress=10)
        await store.add_log(ctx.job_id, f"{self.name} started.", agent=self.key)
        try:
            result = await self.execute(ctx)
            ctx.outputs[self.key] = result
            await store.update_agent(
                ctx.job_id, self.key, status=AgentStatus.COMPLETED, progress=100
            )
            await store.add_log(ctx.job_id, f"{self.name} completed.", agent=self.key)
            return result
        except Exception as exc:  # noqa: BLE001 - report all agent failures
            await store.update_agent(
                ctx.job_id,
                self.key,
                status=AgentStatus.FAILED,
                error=str(exc),
            )
            await store.add_log(
                ctx.job_id, f"{self.name} failed: {exc}", agent=self.key, level="error"
            )
            raise

    @abstractmethod
    async def execute(self, ctx: AgentContext) -> Any:
        """Perform the agent's work and return its output."""
        raise NotImplementedError
