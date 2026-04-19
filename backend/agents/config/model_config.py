"""Model configuration for the ADK-based admin agent stack.

This module is the single source of truth for:
- LLM provider selection
- Model naming
- Connection settings (Ollama / Gemini)
- Authentication (API keys)

IMPORTANT DESIGN RULE:
- NO generation parameters (temperature, top_p, etc.) here
- Those belong at AGENT / SKILL level (per-use control)
"""

from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Optional

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class ModelConfig:
    provider: str
    model_name: str
    base_url: Optional[str]
    api_key: Optional[str]

    @property
    def litellm_model(self) -> str:
        if self.provider == "google":
            return f"gemini/{self.model_name}"
        if self.provider == "ollama":
            return f"ollama/{self.model_name}"
        return self.model_name


def get_model_config() -> ModelConfig:
    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()

    # unified model variable
    model_name = os.getenv("LLM_MODEL", os.getenv("OLLAMA_MODEL", "gemma4")).strip()

    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()

    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("LITELLM_API_KEY")

    return ModelConfig(
        provider=provider,
        model_name=model_name,
        base_url=base_url if provider == "ollama" else None,
        api_key=api_key,
    )


def get_model_uri() -> str:
    """Return provider-qualified model string for LiteLLM/ADK."""
    return get_model_config().litellm_model


def get_llm_client_kwargs() -> dict:
    """
    Return ONLY connection-related kwargs.

    No generation params here.
    """
    cfg = get_model_config()

    kwargs = {
        "model": cfg.litellm_model
    }

    if cfg.provider == "google" and cfg.api_key:
        kwargs["api_key"] = cfg.api_key

    if cfg.provider == "ollama" and cfg.base_url:
        kwargs["api_base"] = cfg.base_url

    return kwargs
