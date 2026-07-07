"""Application configuration loaded from environment variables.

All secrets (like the Groq API key) are read from the environment and are
never hard-coded or sent to the frontend.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.3-70b-versatile", alias="GROQ_MODEL")
    allowed_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="ALLOWED_ORIGINS",
    )
    output_dir: str = Field(default="generated_projects", alias="OUTPUT_DIR")

    @property
    def origins(self) -> List[str]:
        """Return CORS origins as a clean list."""
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def groq_configured(self) -> bool:
        """Whether a usable Groq API key is present."""
        return bool(self.groq_api_key and self.groq_api_key != "your_groq_api_key_here")


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor."""
    return Settings()
