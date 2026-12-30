"""SQLite connectivity checks and local project persistence."""

import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from .project import InvalidProject, Project


def check_sqlite(database: str | Path = ":memory:") -> None:
    """Run a query without creating any application tables."""
    # A SQLite connection's own context manager ends a transaction but leaves
    # the connection open. closing() releases it even if the query fails.
    with closing(sqlite3.connect(database)) as connection:
        result = connection.execute("SELECT 1").fetchone()
        if result != (1,):
            raise sqlite3.DatabaseError("Unexpected result from SELECT 1")


class ProjectConflict(Exception):
    """Another window has already saved a registration or a newer revision."""


_SCHEMA_VERSION = 1
_APPLICATION_ID = 0x524C4159  # RLAY


def default_database() -> Path:
    return Path.home() / ".relay" / "relay.sqlite3"


class ProjectStore:
    def __init__(self, database: Path):
        self.database = database

    @contextmanager
    def _transaction(self, *, create: bool = False):
        # Only startup may create a file. Never silently replace a missing
        # database while the owner is editing. Keep lock waits short for Tk.
        mode = "rwc" if create else "rw"
        uri = f"{self.database.absolute().as_uri()}?mode={mode}"
        with closing(sqlite3.connect(uri, uri=True, timeout=0.25, autocommit=False)) as db:
            with db:
                version = db.execute("PRAGMA user_version").fetchone()[0]
                app_id = db.execute("PRAGMA application_id").fetchone()[0]
                if create and version == 0 and app_id == 0:
                    self._initialize(db)
                elif version != _SCHEMA_VERSION or app_id != _APPLICATION_ID:
                    raise sqlite3.DatabaseError("Unsupported Relay database")
                yield db

    @staticmethod
    def _initialize(db: sqlite3.Connection) -> None:
        if db.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone():
            raise sqlite3.DatabaseError("Unrecognized database contents")
        # The fixed primary key allows at most one game and gives future
        # dependent records a stable identity independent of the game name.
        db.execute("""
            CREATE TABLE project (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT NOT NULL CHECK (length(trim(name)) > 0),
                objective TEXT NOT NULL CHECK (length(trim(objective)) > 0),
                revision INTEGER NOT NULL CHECK (revision > 0)
            ) STRICT
        """)
        db.execute(f"PRAGMA application_id = {_APPLICATION_ID}")
        db.execute(f"PRAGMA user_version = {_SCHEMA_VERSION}")

    def open_project(self) -> Project | None:
        """Initialise storage on first use and read the saved registration."""
        self.database.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with self._transaction(create=True) as db:
            rows = db.execute("SELECT id, name, objective, revision FROM project").fetchmany(2)
            if not rows:
                return None
            if len(rows) != 1 or rows[0][0] != 1:
                raise sqlite3.DatabaseError("Invalid project registration")
            try:
                return Project(*rows[0][1:])
            except InvalidProject as error:
                raise sqlite3.DatabaseError("Invalid project data") from error

    def register(self, project: Project) -> None:
        with self._transaction() as db:
            result = db.execute(
                """INSERT INTO project (id, name, objective, revision)
                   VALUES (1, ?, ?, ?) ON CONFLICT(id) DO NOTHING""",
                (project.name, project.objective, project.revision),
            )
            if result.rowcount != 1:
                raise ProjectConflict

    def update_objective(self, project: Project) -> None:
        # Compare and update in one statement so two editors cannot both win.
        with self._transaction() as db:
            result = db.execute(
                """UPDATE project SET objective = ?, revision = ?
                   WHERE id = 1 AND revision = ? AND name = ?""",
                (project.objective, project.revision, project.revision - 1, project.name),
            )
            if result.rowcount != 1:
                raise ProjectConflict
