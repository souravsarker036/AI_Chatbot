from fastapi import APIRouter, Depends, HTTPException, Response

from app.auth import require_admin
from app.dependencies import get_conversations

router = APIRouter()


@router.get("/api/conversations", dependencies=[Depends(require_admin)])
def list_conversations(conversations=Depends(get_conversations)):
    """Shob conversation er list, shudhu admin dekhte pabe."""
    return conversations.list_all()


@router.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: str, conversations=Depends(get_conversations)):
    conversation = conversations.get(conversation_id)
    if conversation is None:
        raise HTTPException(404, "Conversation not found.")
    return {**conversation, "messages": conversations.get_messages(conversation_id)}


@router.delete("/api/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: str, conversations=Depends(get_conversations)):
    if conversations.get(conversation_id) is None:
        raise HTTPException(404, "Conversation not found.")
    conversations.delete(conversation_id)
    return Response(status_code=204)