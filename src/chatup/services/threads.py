from __future__ import annotations

from uuid import uuid4

from psycopg import Connection
from psycopg.errors import ForeignKeyViolation
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from chatup.repositories.threads import (
    ThreadRecord,
    ensure_thread,
    list_threads,
    update_thread_title,
    thread_belongs_to_user,
)


class UserNotFoundError(Exception):
    """The user has no row in the `users` table (they have never logged in)."""


class ThreadNotFoundError(Exception):
    """The thread doesn't exist, or it belongs to a different user."""


def get_threads_for_user(
    pool: ConnectionPool[Connection[DictRow]], user_id: str
) -> list[ThreadRecord]:
    """Return all threads owned by `user_id`, most recently updated first."""
    return list_threads(pool, user_id)


def create_thread_for_user(
    pool: ConnectionPool[Connection[DictRow]], user_id: str, title: str
) -> ThreadRecord:
    """Create a new thread with a generated UUID and return it.

    Raises UserNotFoundError if the user doesn't exist.
    """
    thread_id = str(uuid4())
    try:
        thread = ensure_thread(pool, user_id, thread_id, title)
    except ForeignKeyViolation as exc:
        raise UserNotFoundError(user_id) from exc
    if thread is None:
        # Only possible if the new UUID is already another user's thread id,
        # or the thread was deleted before it could be read back.
        raise RuntimeError(f"thread {thread_id!r} could not be created")
    return thread


def update_thread_for_user(
    pool: ConnectionPool[Connection[DictRow]],
    user_id: str,
    thread_id: str,
    title: str,
) -> ThreadRecord:
    """Rename the user's thread and return the updated thread.

    Raises ThreadNotFoundError if the thread doesn't exist or isn't theirs.
    """
    thread = update_thread_title(pool, user_id, thread_id, title)
    if thread is None:
        raise ThreadNotFoundError(thread_id)
    return thread


def assert_thread_belongs_to_user (pool: ConnectionPool[Connection[DictRow]], user_id: str, thread_id: str) -> None:
    """Return the users thread or None if it doesn't exist or isn't theirs."""
    if not thread_belongs_to_user(pool, user_id, thread_id):
        raise ThreadNotFoundError(thread_id)
