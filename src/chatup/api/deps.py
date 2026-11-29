from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status


def require_user_id(
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
) -> str:
    user_id = (x_user_id or "").strip()
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    return user_id


def shutdown_runtime() -> None:
    return None

UserIdDep = Annotated[str, Depends(require_user_id)]
