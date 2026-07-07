"""Agent 3 — Image Prompt Agent.

Analyzes the generated content and produces detailed, realistic prompts for
AI image generators (hero banner, about, services, features, icons, etc.).
"""
from __future__ import annotations

import json
from typing import Any, Dict

from agents.base_agent import AgentContext, BaseAgent
from services.groq_service import get_groq_service

SYSTEM_PROMPT = """You are an expert art director who writes precise, richly
detailed prompts for AI image generators (Midjourney/DALL-E/SDXL style). Each
prompt describes subject, composition, lighting, color palette, mood, style,
camera/lens, and aspect ratio. Prompts are realistic and production-ready.
"""

USER_TEMPLATE = """Based on this website content, write detailed image-generation prompts.

WEBSITE CONTENT (JSON):
{content}

Return a JSON object shaped like:
{{
  "hero_banner": string,
  "about_image": string,
  "services_images": [{{ "name": string, "prompt": string }}],
  "feature_images": [{{ "name": string, "prompt": string }}],
  "icons": [{{ "name": string, "prompt": string }}],
  "illustrations": [{{ "name": string, "prompt": string }}],
  "background_images": [{{ "name": string, "prompt": string }}],
  "team_images": [{{ "name": string, "prompt": string }}],
  "product_images": [{{ "name": string, "prompt": string }}]
}}

Match the number of services_images/feature_images to the content items.
Use product_images only if relevant, otherwise []. Each prompt ends with a
suitable aspect ratio hint (e.g. '--ar 16:9').
"""


class ImagePromptAgent(BaseAgent):
    key = "image_prompt"
    name = "Image Prompt Agent"
    description = "Creates detailed prompts for AI image generation."

    async def execute(self, ctx: AgentContext) -> Dict[str, Any]:
        content = ctx.outputs.get("content", {})
        groq = get_groq_service()
        await ctx.store.update_agent(ctx.job_id, self.key, progress=45)
        prompts = await groq.complete_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=USER_TEMPLATE.format(content=json.dumps(content)[:8000]),
            temperature=0.8,
        )
        await ctx.store.update_agent(ctx.job_id, self.key, progress=90)
        return prompts
