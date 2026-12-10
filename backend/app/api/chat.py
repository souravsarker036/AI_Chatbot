from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.dependencies import get_embedder, get_generate, get_store
from app.services.llm_service import LLMError
from app.services.rag import answer_question

router = APIRouter()


class HistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[HistoryMessage] = []


@router.post("/api/chat")
def chat(
    req: ChatRequest,
    embedder=Depends(get_embedder),
    store=Depends(get_store),
    generate=Depends(get_generate),
):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must not be empty")

    history = [m.model_dump() for m in req.history]
    try:
        return answer_question(
            question, embedder, store, history=history, generate=generate
        )
    except LLMError:
        raise HTTPException(
            status_code=502,
            detail="The AI service is not available right now. Please try again.",
        )