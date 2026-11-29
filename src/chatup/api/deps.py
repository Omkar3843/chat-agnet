from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool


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


def get_pool(request: Request) -> ConnectionPool[Connection[DictRow]]:
    """The connection pool created at app startup (see `lifespan` in main.py)."""
    return request.app.state.pool


PoolDep = Annotated[ConnectionPool[Connection[DictRow]], Depends(get_pool)]
