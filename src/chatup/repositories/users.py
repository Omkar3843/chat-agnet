from __future__ import annotations

from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool


def ensure_user(
    pool: ConnectionPool[Connection[DictRow]],
    user_id: str,
    display_name: str | None = None,
) -> DictRow:
    """Create the user if it doesn't exist yet, then return it.

    If the user already exists it is left unchanged (including its display name).
    The pool must be created with ``kwargs={"row_factory": dict_row}`` so rows
    come back as dicts.
    """
    user_id = user_id.strip()
    if not user_id:
        raise ValueError("User id cannot be empty.")
    with pool.connection() as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, display_name)
            VALUES (%s, %s)
            ON CONFLICT (user_id) DO NOTHING
            """,
            (user_id, display_name or user_id),
        )
        row = conn.execute(
            """
            SELECT user_id, display_name, created_at
            FROM users
            WHERE user_id = %s
            """,
            (user_id,),
        ).fetchone()
    if row is None:
        # Only possible if the user was deleted between the INSERT and the SELECT.
        raise RuntimeError(f"user {user_id!r} disappeared while being ensured")
    return row
