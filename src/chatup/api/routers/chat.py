from __future__ import annotations

from fastapi import APIRouter

from chatup.schemas import MessageListResponse

router = APIRouter(prefix="/api/threads", tags=["chat"])


@router.get("/{thread_id}/messages", response_model=MessageListResponse)
def list_messages(thread_id: str, user_id: str) -> MessageListResponse:
    return MessageListResponse(messages=[], thread_id=thread_id)
