"""Application settings, read from environment (and .env for local dev).

TRIP_MODEL and TRIP_MAX_ATTEMPTS configure the planner. ANTHROPIC_API_KEY is
read directly by the Anthropic SDK, so we load .env here to make it visible.
"""

from __future__ import annotations

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Populate os.environ from .env so the Anthropic SDK (which reads the env
# directly) can see ANTHROPIC_API_KEY during local development.
load_dotenv()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TRIP_", protected_namespaces=())

    model: str = "claude-haiku-4-5"
    max_attempts: int = 3


settings = Settings()