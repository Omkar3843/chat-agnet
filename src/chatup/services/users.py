from __future__ import annotations

from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from chatup.repositories.threads import ensure_thread
from chatup.repositories.users import ensure_user

DEFAULT_THREAD_TITLE = "New Chat"


def default_thread_id(user_id: str) -> str:
    return f"{user_id}:main"


def login_user(
    pool: ConnectionPool[Connection[DictRow]],
    user_id: str,
    display_name: str | None = None,
) -> DictRow:
    """Make sure the user and their default `<user_id>:main` thread exist.

    Safe to call on every login: existing rows are left unchanged.
    Raises ValueError if `user_id` is blank.
    """
    display_name = (display_name or "").strip() or None
    user = ensure_user(pool, user_id, display_name)
    ensure_thread(
        pool,
        user["user_id"],
        default_thread_id(user["user_id"]),
        DEFAULT_THREAD_TITLE,
    )
    return user
