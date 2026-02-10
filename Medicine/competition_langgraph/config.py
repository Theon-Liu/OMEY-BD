"""LLM and proxy configuration - loads from .env"""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.language_models import BaseChatModel

# Load .env from langgraph/ directory
_env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path)


def get_proxy() -> dict[str, str] | None:
    proxy = os.getenv("HTTP_PROXY")
    if proxy:
        return {"http": proxy, "https": proxy}
    return None


def get_llm() -> BaseChatModel:
    """Return ChatModel instance based on LLM_PROVIDER env var."""
    provider = os.getenv("LLM_PROVIDER", "anthropic")
    model = os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
    api_key = os.getenv("LLM_API_KEY", "")
    base_url = os.getenv("LLM_BASE_URL") or None
    proxy = os.getenv("HTTP_PROXY") or None

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        kwargs: dict = {
            "model": model,
            "api_key": api_key,
            "temperature": 0,
        }
        if base_url:
            kwargs["base_url"] = base_url
        if proxy:
            import httpx
            kwargs["http_client"] = httpx.Client(proxy=proxy)
        return ChatOpenAI(**kwargs)

    # Default: anthropic
    from langchain_anthropic import ChatAnthropic
    kwargs = {
        "model": model,
        "api_key": api_key,
        "temperature": 0,
        "max_tokens": 4096,
    }
    if base_url:
        kwargs["base_url"] = base_url
    if proxy:
        import httpx
        kwargs["http_client"] = httpx.Client(proxy=proxy)
    return ChatAnthropic(**kwargs)
