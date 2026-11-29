from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from psycopg.rows import class_row
from psycopg_pool import ConnectionPool


@dataclass(frozen=True)
class ThreadRecord:
    thread_id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime


def list_threads(pool: ConnectionPool, user_id: str) -> list[ThreadRecord]:
    """Return all threads owned by `user_id`, most recently updated first."""
    with (
        pool.connection() as conn,
        conn.cursor(row_factory=class_row(ThreadRecord)) as cur,
    ):
        cur.execute(
            """
            SELECT thread_id, user_id, title, created_at, updated_at
            FROM chatup_threads
            WHERE user_id = %s
            ORDER BY updated_at DESC
            """,
            (user_id,),
        )
        return cur.fetchall()


def ensure_thread(
    pool: ConnectionPool, user_id: str, thread_id: str, title: str
) -> ThreadRecord | None:
    """Create the thread if it doesn't exist yet, then return it.

    If the thread already exists it is left unchanged (including its title).
    Returns None if `thread_id` already belongs to a different user.
    """
    with pool.connection() as conn:
        conn.execute(
            """
            INSERT INTO chatup_threads (thread_id, user_id, title)
            VALUES (%s, %s, %s)
            ON CONFLICT (thread_id) DO NOTHING
            """,
            (thread_id, user_id, title),
        )
        with conn.cursor(row_factory=class_row(ThreadRecord)) as cur:
            cur.execute(
                """
                SELECT thread_id, user_id, title, created_at, updated_at
                FROM chatup_threads
                WHERE thread_id = %s AND user_id = %s
                """,
                (thread_id, user_id),
            )
            return cur.fetchone()


def update_thread_title(
    pool: ConnectionPool, user_id: str, thread_id: str, title: str
) -> ThreadRecord | None:
    """Set a new title on the user's thread and bump `updated_at`.

    Returns None if the thread doesn't exist or belongs to a different user.
    """
    with (
        pool.connection() as conn,
        conn.cursor(row_factory=class_row(ThreadRecord)) as cur,
    ):
        cur.execute(
            """
            UPDATE chatup_threads
            SET title = %s, updated_at = now()
            WHERE thread_id = %s AND user_id = %s
            RETURNING thread_id, user_id, title, created_at, updated_at
            """,
            (title, thread_id, user_id),
        )
        return cur.fetchone()


def touch_thread(pool: ConnectionPool, thread_id: str) -> None:
    """Set the thread's `updated_at` to now. Does nothing if the thread doesn't exist."""
    with pool.connection() as conn:
        conn.execute(
            "UPDATE chatup_threads SET updated_at = now() WHERE thread_id = %s",
            (thread_id,),
        )


def thread_belongs_to_user(pool: ConnectionPool, user_id: str, thread_id:str) -> None:
    with pool.connection() as conn:
        row = conn.execute(
            """
            SELECT 1
            FROM chatup_threads
            WHERE thread_id = %s AND user_id = %s
            """,
            (thread_id, user_id),
        ).fetchone()
    return row is not None

