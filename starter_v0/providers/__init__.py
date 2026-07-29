import os

from providers.openai_provider import OpenAIProvider
from providers.openrouter_provider import OpenRouterProvider
from providers.anthropic_provider import AnthropicProvider
from providers.gemini_provider import GeminiProvider


def _normalize_provider_name(name: str) -> str:
    aliases = {
        "openapi": "openai",
        "open_ai": "openai",
    }
    return aliases.get(name, name)


def make_provider(name: str):
    name = _normalize_provider_name(name)
    if name == "openai":
        return OpenAIProvider()
    if name == "openrouter":
        # Compatibility path: if user placed an OpenAI project key in OPENROUTER_API_KEY,
        # route via OpenAI endpoint so commands can still run.
        openrouter_key = os.getenv("OPENROUTER_API_KEY", "")
        if openrouter_key.startswith("sk-proj-") and not os.getenv("OPENAI_API_KEY"):
            return OpenAIProvider(api_key_env="OPENROUTER_API_KEY")
        return OpenRouterProvider()
    if name == "anthropic":
        return AnthropicProvider()
    if name == "gemini":
        return GeminiProvider()
    raise ValueError(f"Unknown provider: {name}")
