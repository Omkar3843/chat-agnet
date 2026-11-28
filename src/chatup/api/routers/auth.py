from __future__ import annotations

from fastapi import APIRouter

from chatup.schemas import LoginRequest, UserResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=UserResponse)
def login(payload: LoginRequest) -> UserResponse:
    return UserResponse(
        user_id=payload.user_id.strip(),
        display_name=payload.display_name.strip(),
    )
