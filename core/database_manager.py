"""
database_manager.py
Database manager for SQLite (local) — Firestore mode is handled by
data.firestore_store and never connects through here.
"""

import os
import logging
from contextlib import contextmanager
from typing import Optional
from core.exceptions import DatabaseError

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database connections.

    ``db_type="firestore"`` is accepted so callers can route on
    ``manager.db_type``, but Firestore has no ``connect()`` — cloud code
    uses ``data.firestore_store`` directly.
    """

    def __init__(self, db_type: str = "sqlite", **kwargs):
        """
        Initialize database manager.

        Args:
            db_type: "sqlite" or "firestore"
            **kwargs: For SQLite: path (str)
        """
        self.db_type = db_type.lower()
        self.connection_params = kwargs

        if self.db_type == "sqlite":
            self.path = kwargs.get("path", "chapters.db")
        elif self.db_type == "firestore":
            pass  # no connection params — data.firestore_store owns the client
        else:
            raise ValueError(f"Unsupported database type: {db_type}")

    @contextmanager
    def connect(self):
        """Context manager for database connections."""
        if self.db_type == "firestore":
            raise DatabaseError("Firestore has no connect(); use data.firestore_store")
        conn = None
        try:
            import sqlite3
            conn = sqlite3.connect(self.path)
            conn.row_factory = sqlite3.Row
            yield conn
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            raise DatabaseError(f"Database connection error: {e}") from e
        finally:
            if conn:
                conn.close()

    def initialize(self, schema_sql: str):
        """Initialize the database with the provided schema."""
        try:
            with self.connect() as conn:
                conn.execute(schema_sql)
                conn.commit()
                logger.info(f"Database initialized: {self.db_type}")
        except Exception as e:
            raise DatabaseError(f"Failed to initialize database: {e}") from e

    def execute(self, query: str, params: tuple = ()):
        """Execute a query and return cursor."""
        try:
            with self.connect() as conn:
                cursor = conn.execute(query, params)
                conn.commit()
                return cursor
        except Exception as e:
            logger.error(f"Query failed: {query} with {params}: {e}")
            raise DatabaseError(f"Failed to execute query: {e}") from e

    def fetchall(self, query: str, params: tuple = ()) -> list:
        """Fetch all rows as list of dictionaries."""
        try:
            with self.connect() as conn:
                cursor = conn.execute(query, params)
                return [dict(row) for row in cursor]
        except Exception as e:
            logger.error(f"Fetch failed: {query}: {e}")
            raise DatabaseError(f"Failed to fetch: {e}") from e

    def fetchone(self, query: str, params: tuple = ()) -> Optional[dict]:
        """Fetch one row as dictionary or None."""
        try:
            with self.connect() as conn:
                cursor = conn.execute(query, params)
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Fetch failed: {query}: {e}")
            raise DatabaseError(f"Failed to fetch: {e}") from e


def get_database_manager() -> DatabaseManager:
    """Get configured database manager based on environment variables."""
    db_type = os.getenv("DB_TYPE", "sqlite").lower()

    if db_type == "firestore":
        return DatabaseManager(db_type="firestore")

    if db_type != "sqlite":
        raise DatabaseError(
            f"Unsupported DB_TYPE={db_type!r} — this project supports "
            "'sqlite' (default) and 'firestore' only")

    from core.settings import get_settings
    settings = get_settings()
    return DatabaseManager(
        db_type="sqlite",
        path=settings.CHAPTERS_DB
    )
