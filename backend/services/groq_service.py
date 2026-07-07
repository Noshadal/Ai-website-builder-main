"""Thin async wrapper around the Groq chat completions API.

The API key is read from settings (environment) and never leaves the backend.
"""
from __future__ import annotations

import asyncio
import json
from typing import Any, Dict, List, Optional

from groq import AsyncGroq

from config.settings import get_settings
from utils.logger import get_logger

logger = get_logger("services.groq")


class GroqServiceError(RuntimeError):
    """Raised when a Groq request fails after retries."""


class GroqService:
    """Reusable client for talking to Groq."""

    def __init__(self) -> None:
        settings = get_settings()
        self._model = settings.groq_model
        self._configured = settings.groq_configured
        self._client: Optional[AsyncGroq] = (
            AsyncGroq(api_key=settings.groq_api_key) if self._configured else None
        )

    @property
    def configured(self) -> bool:
        return self._configured

    async def complete(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        retries: int = 2,
    ) -> str:
        """Run a chat completion and return the text content."""
        if not self._client:
            raise GroqServiceError(
                "GROQ_API_KEY is not configured. Add it to backend/.env"
            )

        messages: List[Dict[str, str]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        last_error: Optional[Exception] = None
        for attempt in range(1, retries + 2):
            try:
                response = await self._client.chat.completions.create(
                    model=self._model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                content = response.choices[0].message.content or ""
                return content.strip()
            except Exception as exc:  # noqa: BLE001 - surface all provider errors
                last_error = exc
                logger.warning("Groq attempt %s/%s failed: %s", attempt, retries + 1, exc)
                await asyncio.sleep(min(2 ** attempt, 8))

        raise GroqServiceError(f"Groq request failed: {last_error}")

    async def complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.6,
        max_tokens: int = 4096,
    ) -> Any:
        """Run a completion that is expected to return JSON, and parse it."""
        raw = await self.complete(
            system_prompt=system_prompt
            + "\n\nRespond ONLY with valid minified JSON. No markdown, no commentary.",
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return _safe_json_parse(raw)


def _safe_json_parse(raw: str) -> Any:
    """Best-effort extraction of a JSON object/array from a model response."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`")
        # remove a leading language hint like "json\n"
        if "\n" in text:
            text = text.split("\n", 1)[1]

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Fallback: grab the outermost {...} or [...] block.
        for opener, closer in (("{", "}"), ("[", "]")):
            start = text.find(opener)
            end = text.rfind(closer)
            if start != -1 and end != -1 and end > start:
                try:
                    return json.loads(text[start : end + 1])
                except json.JSONDecodeError:
                    continue
    raise GroqServiceError("Model did not return parseable JSON")


# Shared singleton
_service: Optional[GroqService] = None


def get_groq_service() -> GroqService:
    """Return a shared GroqService instance."""
    global _service
    if _service is None:
        _service = GroqService()
    return _service
