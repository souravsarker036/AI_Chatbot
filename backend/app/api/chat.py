from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from app.dependencies import (
    get_conversations,
    get_embedder,
    get_generate,
    get_store,
)
from app.ratelimit import chat_limiter
from app.services.llm_service import LLMError
from app.services.rag import answer_question

router = APIRouter()


class HistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[HistoryMessage] = []
    conversation_id: str | None = Field(default=None, max_length=64)


@router.post("/api/chat")
def chat(
    req: ChatRequest,
    request: Request,
    embedder=Depends(get_embedder),
    store=Depends(get_store),
    generate=Depends(get_generate),
    conversations=Depends(get_conversations),
):
    client = request.client.host if request.client else "unknown"
    if not chat_limiter.allow(client):
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a minute and try again.",
            headers={"Retry-After": "60"},
        )

    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must not be empty")

    if req.conversation_id and conversations.get(req.conversation_id) is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    history = [m.model_dump() for m in req.history]
    try:
        result = answer_question(
            question, embedder, store, history=history, generate=generate
        )
    except LLMError:
        raise HTTPException(
            status_code=502,
            detail="The AI service is not available right now. Please try again.",
        )

    # uttor peyei save kori, AI fail korle kichu save hoy na
    conversation_id = req.conversation_id or conversations.create(question)["id"]
    conversations.add_message(conversation_id, "user", question)
    conversations.add_message(
        conversation_id, "assistant", result["answer"], sources=result["sources"]
    )
    return {**result, "conversation_id": conversation_id}