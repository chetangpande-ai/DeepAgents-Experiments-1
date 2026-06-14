"""Runtime configuration for real LLM-backed lessons."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


@dataclass(frozen=True)
class RuntimeConfig:
    model: str | None
    api_key: str | None
    base_url: str | None


def load_runtime_config() -> RuntimeConfig:
    """Load .env and normalize OpenAI/Mesh-style settings."""

    load_dotenv()
    return RuntimeConfig(
        model=os.getenv("QE_AGENT_MODEL") or None,
        api_key=os.getenv("MESH_API_KEY") or os.getenv("OPENAI_API_KEY") or None,
        base_url=os.getenv("MESH_API_URL") or os.getenv("OPENAI_BASE_URL") or None,
    )


def build_real_chat_model() -> ChatOpenAI:
    """Build an OpenAI-compatible chat model from .env settings."""

    config = load_runtime_config()
    if not config.model:
        raise RuntimeError("Set QE_AGENT_MODEL in .env before running --real.")
    if not config.api_key:
        raise RuntimeError("Set OPENAI_API_KEY or MESH_API_KEY in .env before running --real.")

    model_name = config.model.removeprefix("openai:")
    return ChatOpenAI(
        model=model_name,
        api_key=config.api_key,
        base_url=config.base_url,
        temperature=0,
    )

