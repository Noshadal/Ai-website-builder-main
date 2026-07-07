"""Agent 5 — Project Organizer Agent.

Collects every other agent's output and writes an organized project folder:

    <Slug>_Website/
      content/website_content.md
      images/image_prompts.md
      design/design_report.md
      design/screenshots/
      reports/summary.md
      project.json
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from agents.base_agent import AgentContext, BaseAgent
from config.settings import get_settings
from utils.file_utils import ensure_dir, remove_dir, slugify, write_text


class ProjectOrganizerAgent(BaseAgent):
    key = "organizer"
    name = "Project Organizer Agent"
    description = "Packages all outputs into one organized project folder."

    async def execute(self, ctx: AgentContext) -> Dict[str, Any]:
        settings = get_settings()
        content = ctx.outputs.get("content", {}) or {}
        image_prompts = ctx.outputs.get("image_prompt", {}) or {}
        design = ctx.outputs.get("design_research", {}) or {}

        site_name = (
            content.get("site_name") if isinstance(content, dict) else None
        ) or ctx.prompt
        slug = slugify(site_name)
        project_name = f"{slug}_website"

        base = Path(settings.output_dir) / ctx.job_id / project_name
        remove_dir(base)
        ensure_dir(base)
        ensure_dir(base / "content")
        ensure_dir(base / "images")
        ensure_dir(base / "design" / "screenshots")
        ensure_dir(base / "reports")

        await ctx.store.update_agent(ctx.job_id, self.key, progress=40)

        write_text(base / "content" / "website_content.md", _content_md(content))
        write_text(base / "images" / "image_prompts.md", _image_prompts_md(image_prompts))
        write_text(base / "design" / "design_report.md", _design_md(design))
        write_text(
            base / "design" / "screenshots" / "README.md",
            "# Screenshots\n\nDrop captured design-reference screenshots here.\n",
        )
        write_text(
            base / "reports" / "summary.md",
            _summary_md(ctx.prompt, site_name, content, image_prompts, design),
        )

        await ctx.store.update_agent(ctx.job_id, self.key, progress=75)

        project_json = {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "prompt": ctx.prompt,
            "site_name": site_name,
            "project_name": project_name,
            "content": content,
            "image_prompts": image_prompts,
            "design_report": design,
        }
        write_text(base / "project.json", json.dumps(project_json, indent=2))

        await ctx.store.update_agent(ctx.job_id, self.key, progress=95)

        return {
            "project_name": project_name,
            "project_dir": str(base),
            "files": [
                "content/website_content.md",
                "images/image_prompts.md",
                "design/design_report.md",
                "reports/summary.md",
                "project.json",
            ],
        }


# ---------------------------------------------------------------------------
# Markdown renderers
# ---------------------------------------------------------------------------
def _md_list(items: Any, renderer) -> str:
    if not isinstance(items, list) or not items:
        return "_None provided._\n"
    return "\n".join(renderer(i) for i in items) + "\n"


def _content_md(c: Dict[str, Any]) -> str:
    if not isinstance(c, dict):
        return "# Website Content\n\n_No content generated._\n"
    lines = [f"# {c.get('site_name', 'Website')} — Content", ""]
    if c.get("tagline"):
        lines += [f"> {c['tagline']}", ""]
    seo = c.get("seo", {})
    if seo:
        lines += ["## SEO", f"- **Title:** {seo.get('title', '')}",
                  f"- **Description:** {seo.get('description', '')}",
                  f"- **Keywords:** {', '.join(seo.get('keywords', []))}", ""]
    hero = c.get("hero", {})
    if hero:
        lines += ["## Hero", f"**{hero.get('headline', '')}**", "",
                  hero.get("subheadline", ""),
                  f"\n_CTA:_ {hero.get('cta_primary', '')} / {hero.get('cta_secondary', '')}", ""]
    about = c.get("about", {})
    if about:
        lines += [f"## {about.get('heading', 'About Us')}", about.get("body", ""), ""]

    lines += ["## Services", _md_list(c.get("services"),
              lambda s: f"### {s.get('title', '')}\n{s.get('description', '')}")]
    lines += ["## Features", _md_list(c.get("features"),
              lambda s: f"- **{s.get('title', '')}** — {s.get('description', '')}")]
    lines += ["## Benefits", _md_list(c.get("benefits"),
              lambda s: f"- **{s.get('title', '')}** — {s.get('description', '')}")]
    lines += ["## Process", _md_list(c.get("process"),
              lambda s: f"{s.get('step', '')}. **{s.get('title', '')}** — {s.get('description', '')}")]
    lines += ["## Testimonials", _md_list(c.get("testimonials"),
              lambda s: f"> {s.get('quote', '')}\n> — **{s.get('name', '')}**, {s.get('role', '')}")]

    pricing = c.get("pricing")
    if isinstance(pricing, list) and pricing:
        lines += ["## Pricing", _md_list(pricing,
                  lambda p: f"### {p.get('plan', '')} — {p.get('price', '')}\n"
                            + "\n".join(f"- {f}" for f in p.get('features', []))
                            + f"\n_CTA:_ {p.get('cta', '')}")]

    lines += ["## FAQ", _md_list(c.get("faq"),
              lambda f: f"**Q: {f.get('question', '')}**\nA: {f.get('answer', '')}")]

    contact = c.get("contact", {})
    if contact:
        lines += [f"## {contact.get('heading', 'Contact')}", contact.get("body", ""),
                  f"- Email: {contact.get('email', '')}",
                  f"- Phone: {contact.get('phone', '')}",
                  f"- Address: {contact.get('address', '')}", ""]
    cta = c.get("cta", {})
    if cta:
        lines += [f"## {cta.get('heading', 'Call To Action')}", cta.get("body", ""),
                  f"_Button:_ {cta.get('button', '')}", ""]
    footer = c.get("footer", {})
    if footer:
        lines += ["## Footer", footer.get("about", ""),
                  f"_Links:_ {', '.join(footer.get('links', []))}",
                  footer.get("copyright", ""), ""]
    return "\n".join(lines)


def _prompt_group(title: str, items: Any) -> str:
    header = f"## {title}\n\n"
    if isinstance(items, str):
        return header + items + "\n\n"
    if isinstance(items, list) and items:
        return header + "\n".join(
            f"- **{i.get('name', 'Image')}:** {i.get('prompt', '')}" for i in items
        ) + "\n\n"
    return header + "_None._\n\n"


def _image_prompts_md(p: Dict[str, Any]) -> str:
    if not isinstance(p, dict):
        return "# Image Prompts\n\n_No prompts generated._\n"
    out = ["# AI Image Generation Prompts", ""]
    out.append(_prompt_group("Hero Banner", p.get("hero_banner")))
    out.append(_prompt_group("About Image", p.get("about_image")))
    out.append(_prompt_group("Services Images", p.get("services_images")))
    out.append(_prompt_group("Feature Images", p.get("feature_images")))
    out.append(_prompt_group("Icons", p.get("icons")))
    out.append(_prompt_group("Illustrations", p.get("illustrations")))
    out.append(_prompt_group("Background Images", p.get("background_images")))
    out.append(_prompt_group("Team Images", p.get("team_images")))
    out.append(_prompt_group("Product Images", p.get("product_images")))
    return "\n".join(out)


def _design_md(d: Dict[str, Any]) -> str:
    if not isinstance(d, dict):
        return "# Design Report\n\n_No report generated._\n"
    lines = ["# Design Inspiration Report", "",
             "## Overview", d.get("overview", ""), "",
             "## Recommended Direction", d.get("recommended_direction", ""), ""]
    lines += ["## Inspirations", _md_list(d.get("inspirations"), lambda i: (
        f"### {i.get('website_name', '')} — {i.get('design_title', '')}\n"
        f"- URL: {i.get('design_url', '')}\n"
        f"- Palette: {', '.join(i.get('color_palette', []))}\n"
        f"- Typography: {i.get('typography', '')}\n"
        f"- Layout: {i.get('layout_style', '')}\n"
        f"- Components: {', '.join(i.get('ui_components', []))}\n"
        f"- Why it matches: {i.get('why_it_matches', '')}"
    ))]
    palette = d.get("global_palette")
    lines += ["## Global Palette", _md_list(palette,
              lambda p: f"- **{p.get('name', '')}** `{p.get('hex', '')}` — {p.get('usage', '')}")]
    typ = d.get("typography_system", {})
    if typ:
        lines += ["## Typography System",
                  f"- Heading: {typ.get('heading_font', '')}",
                  f"- Body: {typ.get('body_font', '')}",
                  f"- Notes: {typ.get('notes', '')}", ""]
    lines += ["## Layout Guidelines",
              _md_list(d.get("layout_guidelines"), lambda g: f"- {g}")]
    lines += ["## Component Recommendations",
              _md_list(d.get("component_recommendations"), lambda g: f"- {g}")]
    return "\n".join(lines)


def _summary_md(prompt, site_name, content, images, design) -> str:
    n_services = len(content.get("services", [])) if isinstance(content, dict) else 0
    n_inspo = len(design.get("inspirations", [])) if isinstance(design, dict) else 0
    return "\n".join([
        "# Project Summary", "",
        f"- **Prompt:** {prompt}",
        f"- **Site name:** {site_name}",
        f"- **Services:** {n_services}",
        f"- **Design inspirations:** {n_inspo}",
        f"- **Generated:** {datetime.utcnow().isoformat()}Z", "",
        "## Contents",
        "- `content/website_content.md` — full website copy",
        "- `images/image_prompts.md` — AI image generation prompts",
        "- `design/design_report.md` — design inspiration report",
        "- `project.json` — machine-readable full project data", "",
    ])
