"""Agent 2 — Content Creation Agent.

Generates complete, professional, SEO-friendly website copy for the project.
"""
from __future__ import annotations

from typing import Any, Dict

from agents.base_agent import AgentContext, BaseAgent
from services.groq_service import get_groq_service

SYSTEM_PROMPT = """You are a senior website copywriter and content strategist.
You write professional, modern, SEO-friendly, human-sounding, and unique website
content that is ready to use. You never write placeholder text like 'lorem ipsum'.
"""

USER_TEMPLATE = """Create complete website content for the following project:

PROJECT: {prompt}

Return a JSON object with these keys (each value is ready-to-use marketing copy):
{{
  "site_name": string,
  "tagline": string,
  "seo": {{ "title": string, "description": string, "keywords": [string] }},
  "hero": {{ "headline": string, "subheadline": string, "cta_primary": string, "cta_secondary": string }},
  "about": {{ "heading": string, "body": string }},
  "services": [{{ "title": string, "description": string }}],
  "features": [{{ "title": string, "description": string }}],
  "benefits": [{{ "title": string, "description": string }}],
  "process": [{{ "step": number, "title": string, "description": string }}],
  "testimonials": [{{ "name": string, "role": string, "quote": string }}],
  "pricing": [{{ "plan": string, "price": string, "features": [string], "cta": string }}],
  "faq": [{{ "question": string, "answer": string }}],
  "contact": {{ "heading": string, "body": string, "email": string, "phone": string, "address": string }},
  "cta": {{ "heading": string, "body": string, "button": string }},
  "footer": {{ "about": string, "links": [string], "copyright": string }}
}}

Provide 3-6 items for services, features, benefits, process, testimonials, and faq.
Include pricing only if it makes sense for this type of business (otherwise use []).
"""


class ContentAgent(BaseAgent):
    key = "content"
    name = "Content Creation Agent"
    description = "Generates professional, SEO-friendly website copy."

    async def execute(self, ctx: AgentContext) -> Dict[str, Any]:
        groq = get_groq_service()
        await ctx.store.update_agent(ctx.job_id, self.key, progress=40)
        content = await groq.complete_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_TEMPLATE.format(prompt=ctx.prompt),
            temperature=0.75,
        )
        await ctx.store.update_agent(ctx.job_id, self.key, progress=90)
        return content
