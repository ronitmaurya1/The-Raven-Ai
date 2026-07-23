"""
config.py
---------
Centralized configuration for the AI Chatbot backend.

All settings are loaded from environment variables (via a .env file in
development). Using an OpenAI-COMPATIBLE API means you can point this
app at OpenAI itself, or at any other provider that implements the same
REST interface (e.g. Groq, Together AI, Ollama's OpenAI-compatible
endpoint, Azure OpenAI, OpenRouter, etc.) just by changing env vars —
no code changes required.
"""

import os
from dotenv import load_dotenv

# Load variables from a .env file into the process environment.
# In production you'd typically set real environment variables instead
# of shipping a .env file.
load_dotenv()


class Settings:
    """
    Simple settings container. Reads values from environment variables
    with sensible defaults so the app can still boot (and fail loudly
    later) even if something is missing.
    """

    # --- LLM Provider Settings -------------------------------------------------
    # Base URL of the OpenAI-compatible API.
    # Examples:
    #   OpenAI:      https://api.openai.com/v1
    #   Groq:        https://api.groq.com/openai/v1
    #   Ollama:      http://localhost:11434/v1
    #   OpenRouter:  https://openrouter.ai/api/v1
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    # API key for the provider above.
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Which chat model to use (must exist on the provider you configured).
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # System prompt that defines the assistant's persona/behavior.
    SYSTEM_PROMPT: str = os.getenv(
        "SYSTEM_PROMPT",
        "You are a helpful, friendly AI assistant. Answer clearly and concisely, "
        "using Markdown formatting (including code blocks with language tags) "
        "when it improves readability.",
    )

    # Sampling temperature (creativity vs. determinism). 0.0 - 2.0
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))

    # Max tokens the model is allowed to generate per response.
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "1024"))

    # --- Server Settings ---------------------------------------------------
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    # Comma-separated list of allowed CORS origins (e.g. for a separately
    # hosted frontend). "*" allows all origins — fine for local dev.
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")


# Single shared settings instance used throughout the app.
settings = Settings()
