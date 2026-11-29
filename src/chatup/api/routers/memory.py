from __future__ import annotations

from fastapi import APIRouter

from chatup.api.deps import UserIdDep
from chatup.schemas import MemoryListResponse

router = APIRouter(prefix="/api/memory", tags=["memory"])


@router.get("/", response_model=MemoryListResponse)
def list_memory(user_id: UserIdDep) -> MemoryListResponse:
    return MemoryListResponse(profile=[], semantic=[], episodic=[], procedural=[])
