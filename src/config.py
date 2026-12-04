"""Configuration loader for Closetly AI.

Loads environment variables from a local `.env` file so secrets like
GROQ_API_KEY are never hardcoded or committed to version control.
"""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
_PLACEHOLDER_KEY = "your_groq_api_key_here"


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""

    groq_api_key: str
    groq_model: str = DEFAULT_GROQ_MODEL


def load_settings(env_path: str | None = None) -> Settings:
    """Load and validate settings from `.env` and process environment.

    Args:
        env_path: Optional path to a `.env` file. If omitted, searches default locations.

    Returns:
        Validated Settings instance.

    Raises:
        ValueError: If GROQ_API_KEY is missing or still set to the placeholder value.
    """
    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == _PLACEHOLDER_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing or not configured. "
            "Add your real key to the local .env file before running."
        )

    model = os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL).strip() or DEFAULT_GROQ_MODEL
    return Settings(groq_api_key=api_key, groq_model=model)
