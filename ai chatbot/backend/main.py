"""
main.py
-------
FastAPI backend for the AI Chatbot.

- Serves the frontend (static files).
- Exposes POST /api/chat which streams the AI's reply back to the
  browser token-by-token (Server-Sent-Events style streaming) using
  an OpenAI-compatible Chat Completions API.

Because we use the official `openai` Python SDK pointed at a
configurable `base_url`, you can swap providers (OpenAI, Groq, Ollama,
OpenRouter, etc.) just by editing your .env file.
"""

import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI

from config import settings
from models import ChatRequest

app = FastAPI(title="AI Chatbot")

# Allow the frontend (even if hosted separately) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenAI-compatible client. Works with any provider that speaks the
# same API shape — just change OPENAI_BASE_URL / OPENAI_API_KEY.
client = OpenAI(
    api_key=settings.OPENAI_API_KEY,
    base_url=settings.OPENAI_BASE_URL,
)


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Streams the AI's reply back to the client as Server-Sent Events (SSE).
    Each event's `data` field is a small JSON chunk: {"content": "..."}.
    A final `data: [DONE]` event signals the stream has ended.
    """

    # Prepend the system prompt so the model knows how to behave.
    messages = [{"role": "system", "content": settings.SYSTEM_PROMPT}]
    messages += [{"role": m.role, "content": m.content} for m in request.messages]

    def event_stream():
        try:
            stream = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    payload = json.dumps({"content": delta.content})
                    yield f"data: {payload}\n\n"

            yield "data: [DONE]\n\n"

        except Exception as e:
            # Send the error to the frontend instead of crashing silently.
            error_payload = json.dumps({"error": str(e)})
            yield f"data: {error_payload}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/api/health")
async def health():
    """Simple health check endpoint."""
    return {"status": "ok", "model": settings.OPENAI_MODEL}


# Serve the frontend (index.html, style.css, script.js) as static files.
# Must be mounted last so it doesn't shadow the /api routes above.
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=True)
