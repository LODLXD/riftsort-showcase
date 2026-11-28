"""SQLite connection, schema and additive migrations.

Deliberately without an ORM: everything uses placeholder SQL (?), so no input
ever becomes part of an SQL statement.
"""

from __future__ import annotations

import os
import re
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

DEFAULT_PATH = Path("data") / "riftsort.sqlite"

# Identifiers (tables, columns) cannot be passed as placeholders.
# So only simple names are allowed, never anything from a request.
_IDENTIFIER = re.compile(r"^[a-z_][a-z0-9_]*$")

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (
  key        TEXT PRIMARY KEY,
  value      TEXT NOT NULL,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""
# OPEN: cards, bins, sort_rules, runs, scans (see docs/project-plan.md, section 9)
# arrive with the milestones once the card list, number of bins and sorting
# criteria are settled (docs/open-questions.md, questions 3 to 5).


def resolve_path(path: str | None = None) -> str:
    return path or os.environ.get("DB_PATH") or str(DEFAULT_PATH)


class Database:
    """One connection for the whole process.

    FastAPI runs plain routes in a thread pool. sqlite3 allows that with
    check_same_thread=False, and the lock makes sure two threads never work
    on the same connection at the same time.
    """

    def __init__(self, path: str | None = None) -> None:
        self.path = resolve_path(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        # isolation_level=None: autocommit. Multi-step changes go explicitly
        # through transaction() instead of staying open implicitly.
        self.conn = sqlite3.connect(self.path, check_same_thread=False, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        with self.lock:
            # WAL: reads do not block writes, which matters when UI and cycle access it at the same time
            self.conn.execute("PRAGMA journal_mode = WAL")
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.execute("PRAGMA busy_timeout = 5000")
            self.conn.executescript(SCHEMA)
            self.migrate()

    def migrate(self) -> None:
        """Additive migrations only, so old databases grow with each start."""
        # Example for later: self.add_column_if_missing("scans", "note", "TEXT")

    def add_column_if_missing(self, table: str, column: str, definition: str) -> bool:
        if not _IDENTIFIER.match(table) or not _IDENTIFIER.match(column):
            raise ValueError(f"Invalid identifier: {table}.{column}")
        with self.lock:
            columns = {row["name"] for row in self.conn.execute(f"PRAGMA table_info({table})")}
            if not columns:
                raise ValueError(f"Table {table} does not exist")
            if column in columns:
                return False
            self.conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
            return True

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        with self.lock:
            self.conn.execute("BEGIN")
            try:
                yield self.conn
            except BaseException:
                self.conn.execute("ROLLBACK")
                raise
            self.conn.execute("COMMIT")

    def checkpoint(self) -> None:
        """Writes the WAL back into the main file so it does not grow forever."""
        with self.lock:
            self.conn.execute("PRAGMA wal_checkpoint(PASSIVE)")

    def close(self) -> None:
        # May be called more than once (app lifespan and test fixture)
        with self.lock:
            self.conn.close()
