"""SQLite connectivity checks."""

import sqlite3
from contextlib import closing
from pathlib import Path


def check_sqlite(database: str | Path = ":memory:") -> None:
    """Run a query without creating any application tables."""
    # A SQLite connection's own context manager ends a transaction but leaves
    # the connection open. closing() releases it even if the query fails.
    with closing(sqlite3.connect(database)) as connection:
        result = connection.execute("SELECT 1").fetchone()
        if result != (1,):
            raise sqlite3.DatabaseError("Unexpected result from SELECT 1")
