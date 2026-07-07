"""Design inspiration research helpers.

We combine two strategies:

1. A Groq-driven analysis that produces structured, project-specific design
   inspiration (color palettes, typography, layout, UI components).
2. An optional, best-effort web lookup (BeautifulSoup over public search) that
   never blocks the pipeline if a site is unreachable or blocks scraping.

Design galleries like Dribbble/Behance actively block scraping, so the web step
is intentionally defensive: any failure degrades gracefully to Groq-only output.
"""
from __future__ import annotations

from typing import Dict, List

import httpx
from bs4 import BeautifulSoup

from utils.logger import get_logger

logger = get_logger("services.design_research")

INSPIRATION_SOURCES = ["Dribbble", "Behance", "Awwwards", "Pinterest", "Envato"]


async def fetch_reference_titles(query: str, limit: int = 5) -> List[Dict[str, str]]:
    """Best-effort fetch of public design references.

    Returns a list of {source, title, url}. On any failure returns an empty
    list so the pipeline continues with Groq-generated inspiration only.
    """
    results: List[Dict[str, str]] = []
    search_url = "https://duckduckgo.com/html/"
    params = {"q": f"{query} website design inspiration dribbble behance awwwards"}
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
        )
    }

    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            resp = await client.get(search_url, params=params, headers=headers)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for link in soup.select("a.result__a")[:limit]:
                title = link.get_text(strip=True)
                href = link.get("href", "")
                if title and href:
                    source = next(
                        (s for s in INSPIRATION_SOURCES if s.lower() in href.lower()),
                        "Web",
                    )
                    results.append({"source": source, "title": title, "url": href})
    except Exception as exc:  # noqa: BLE001 - never break the pipeline
        logger.warning("Design reference lookup failed (continuing): %s", exc)

    return results
