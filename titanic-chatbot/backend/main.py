from __future__ import annotations

import base64
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import ask_question


app = FastAPI(title="Titanic Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow Streamlit from localhost
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    chart_base64: Optional[str] = None


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Accept a natural language question and return the agent's answer
    plus an optional chart (as base64-encoded PNG) if one was created.

    Any internal error is caught and returned as a plain-text answer
    instead of an HTTP 500 so the frontend can display the message.
    """
    try:
        answer, chart_bytes = ask_question(request.question)

        chart_b64: Optional[str] = None
        if chart_bytes:
            chart_b64 = base64.b64encode(chart_bytes).decode("utf-8")

        return ChatResponse(answer=answer, chart_base64=chart_b64)
    except Exception as exc:  # noqa: BLE001
        # Surface the error message to the UI to aid debugging.
        return ChatResponse(
            answer=f"Backend error: {type(exc).__name__}: {exc}",
            chart_base64=None,
        )


@app.get("/")
async def root():
    return {"message": "Titanic Chatbot API is running."}

