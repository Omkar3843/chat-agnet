from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from chatup.api.deps import PoolDep, UserIdDep
from chatup.repositories.threads import ThreadRecord
from chatup.schemas import ThreadCreate, ThreadResponse, ThreadUpdate
from chatup.services.threads import (
    ThreadNotFoundError,
    UserNotFoundError,
    create_thread_for_user,
    get_threads_for_user,
    update_thread_for_user,
)

router = APIRouter(prefix="/api/threads", tags=["threads"])


def _to_response(thread: ThreadRecord) -> ThreadResponse:
    return ThreadResponse(
        thread_id=thread.thread_id,
        title=thread.title,
        created_at=thread.created_at.isoformat(),
        updated_at=thread.updated_at.isoformat(),
    )


@router.get("/", response_model=list[ThreadResponse])
def list_threads(user_id: UserIdDep, pool: PoolDep) -> list[ThreadResponse]:
    return [_to_response(thread) for thread in get_threads_for_user(pool, user_id)]


@router.post("/", response_model=ThreadResponse, status_code=status.HTTP_201_CREATED)
def create_thread(
    payload: ThreadCreate, user_id: UserIdDep, pool: PoolDep
) -> ThreadResponse:
    try:
        thread = create_thread_for_user(pool, user_id, payload.title)
    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unknown user. Log in first.",
        ) from exc
    return _to_response(thread)


@router.patch("/{thread_id}", response_model=ThreadResponse)
def update_thread(
    thread_id: str, payload: ThreadUpdate, user_id: UserIdDep, pool: PoolDep
) -> ThreadResponse:
    try:
        thread = update_thread_for_user(pool, user_id, thread_id, payload.title)
    except ThreadNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        ) from exc
    return _to_response(thread)
