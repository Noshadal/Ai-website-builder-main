"""Agent 4 — Design Research Agent.

Researches design inspiration (Dribbble/Behance/Awwwards/Pinterest/Envato) and
produces a structured Design Inspiration Report. It combines a defensive web
lookup with Groq-driven design analysis so the pipeline never stalls.
"""
from __future__ import annotations

import json
from typing import Any, Dict

from agents.base_agent import AgentContext, BaseAgent
from services.design_research_service import fetch_reference_titles
from services.groq_service import get_groq_service

SYSTEM_PROMPT = """You are a senior product designer and design researcher.
You collect design INSPIRATION (never copies) and explain why each direction
fits a project. You are precise about color palettes (hex), typography pairings,
layout style, and UI components.
"""

USER_TEMPLATE = """Create a Design Inspiration Report for this project.

PROJECT: {prompt}

WEB REFERENCES FOUND (may be empty):
{references}

Return a JSON object shaped like:
{{
  "overview": string,
  "recommended_direction": string,
  "inspirations": [{{
    "website_name": string,
    "design_title": string,
    "design_url": string,
    "color_palette": [string],
    "typography": string,
    "layout_style": string,
    "ui_components": [string],
    "why_it_matches": string
  }}],
  "global_palette": [{{ "name": string, "hex": string, "usage": string }}],
  "typography_system": {{ "heading_font": string, "body_font": string, "notes": string }},
  "layout_guidelines": [string],
  "component_recommendations": [string]
}}

Provide 4-6 inspirations. Prefer the provided web references for
website_name/design_url when available; otherwise use realistic well-known
sources from Dribbble, Behance, Awwwards, Pinterest, or Envato.
"""


class DesignResearchAgent(BaseAgent):
    key = "design_research"
    name = "Design Research Agent"
    description = "Collects design inspiration and builds a design report."

    async def execute(self, ctx: AgentContext) -> Dict[str, Any]:
        content = ctx.outputs.get("content", {})
        site_name = content.get("site_name") if isinstance(content, dict) else None
        query = site_name or ctx.prompt

        await ctx.store.update_agent(ctx.job_id, self.key, progress=30)
        references = await fetch_reference_titles(query)
        await ctx.store.add_log(
            ctx.job_id,
            f"Found {len(references)} web reference(s) for inspiration.",
            agent=self.key,
        )

        groq = get_groq_service()
        await ctx.store.update_agent(ctx.job_id, self.key, progress=60)
        report = await groq.complete_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_TEMPLATE.format(
                prompt=ctx.prompt, references=json.dumps(references)
            ),
            temperature=0.7,
        )
        if isinstance(report, dict):
            report["raw_references"] = references
        await ctx.store.update_agent(ctx.job_id, self.key, progress=90)
        return report
