"""
models.py
---------
Request/response schemas used by the FastAPI backend.
"""

from pydantic import BaseModel
from typing import List, Literal


class ChatMessage(BaseModel):
    """A single message in the conversation (sent from frontend)."""
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    """Body of POST /api/chat — the full conversation so far."""
    messages: List[ChatMessage]
