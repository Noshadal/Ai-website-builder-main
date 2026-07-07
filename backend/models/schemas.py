"""Pydantic models shared across the API and agents."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    """Lifecycle state for a single agent."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class JobStatus(str, Enum):
    """Lifecycle state for an overall generation job."""

    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class GenerateRequest(BaseModel):
    """Incoming request: the single prompt the user provides."""

    prompt: str = Field(..., min_length=3, description="What website to build")


class LogEntry(BaseModel):
    """A single timestamped log line."""

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    level: str = "info"  # info | error
    agent: str = "system"
    message: str


class AgentState(BaseModel):
    """Live state for a single agent within a job."""

    key: str
    name: str
    description: str
    status: AgentStatus = AgentStatus.PENDING
    progress: int = 0  # 0-100
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    error: Optional[str] = None


class JobState(BaseModel):
    """Full state of a generation job, returned to the frontend on polling."""

    job_id: str
    prompt: str
    status: JobStatus = JobStatus.QUEUED
    progress: int = 0  # 0-100 overall
    created_at: datetime = Field(default_factory=datetime.utcnow)
    finished_at: Optional[datetime] = None
    agents: List[AgentState] = Field(default_factory=list)
    logs: List[LogEntry] = Field(default_factory=list)
    error: Optional[str] = None
    download_ready: bool = False
    result_summary: Optional[Dict[str, Any]] = None


class JobCreatedResponse(BaseModel):
    """Returned immediately when a job is accepted."""

    job_id: str
    status: JobStatus
