from __future__ import annotations

from psycopg import Connection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import ConnectionPool

from chatup.config import get_settings


def create_pool() -> ConnectionPool[Connection[DictRow]]:
    """Create the app's Postgres connection pool from the config settings.

    Rows come back as dicts, which the repository functions rely on.
    """
    settings = get_settings()
    return ConnectionPool(
        conninfo=settings.database_url,
        min_size=settings.postgres_pool_min_size,
        max_size=settings.postgres_pool_max_size,
        open=settings.postgres_pool_open,
        connection_class=Connection[DictRow],
        kwargs={"row_factory": dict_row},
    )
