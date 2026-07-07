"""Central agent registry — the single place to plug in new agents.

The Manager Agent iterates ``AGENT_PIPELINE`` in order. To add a new agent,
implement a ``BaseAgent`` subclass and append its factory here. Nothing else
in the codebase needs to change (future-ready / open for extension).
"""
from __future__ import annotations

from typing import Callable, List

from agents.base_agent import BaseAgent
from agents.content_agent import ContentAgent
from agents.design_research_agent import DesignResearchAgent
from agents.image_prompt_agent import ImagePromptAgent
from agents.project_organizer_agent import ProjectOrganizerAgent

# Ordered pipeline of agent factories (excluding the Manager, which runs them).
AGENT_PIPELINE: List[Callable[[], BaseAgent]] = [
    ContentAgent,
    ImagePromptAgent,
    DesignResearchAgent,
    ProjectOrganizerAgent,
]


def build_pipeline() -> List[BaseAgent]:
    """Instantiate a fresh pipeline of agents."""
    return [factory() for factory in AGENT_PIPELINE]
