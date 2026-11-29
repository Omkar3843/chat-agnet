from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from chatup.api.deps import PoolDep, UserIdDep
from chatup.repositories.threads import touch_thread
from chatup.schemas import ChatRequest, ChatResponse, MessageListResponse
from chatup.services.chat import chat_once
from chatup.services.threads import ThreadNotFoundError

router = APIRouter(prefix="/api/threads", tags=["chat"])


@router.get("/{thread_id}/messages", response_model=MessageListResponse)
def list_messages(thread_id: str, user_id: str) -> MessageListResponse:
    return MessageListResponse(messages=[], thread_id=thread_id)


@router.post("/{thread_id}/chat", response_model=ChatResponse)
def chat_in_thread(
    thread_id: str,
    body: ChatRequest,
    pool: PoolDep,
    user_id: UserIdDep,
) -> ChatResponse:
    try:
        reply, thread_id = chat_once(pool, user_id, thread_id, body.message)
    except ThreadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        ) from exc

    # chat_once has already checked that the thread belongs to this user.
    touch_thread(pool, thread_id)
    return ChatResponse(reply=reply, thread_id=thread_id)
