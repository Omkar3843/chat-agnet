from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from chatup.api.deps import PoolDep
from chatup.schemas import LoginRequest, UserResponse
from chatup.services.users import login_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=UserResponse)
def login(payload: LoginRequest, pool: PoolDep) -> UserResponse:
    try:
        user = login_user(pool, payload.user_id, payload.display_name)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return UserResponse(user_id=user["user_id"], display_name=user["display_name"])
