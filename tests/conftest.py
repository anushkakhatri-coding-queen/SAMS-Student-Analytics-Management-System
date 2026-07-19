"""
Shared pytest fixtures for SAMS tests.

Each test gets a brand-new, empty SQLite database created from schema.sql,
so tests never touch or depend on the real sams.db file used by the app.
"""

import sqlite3
from pathlib import Path

import pytest

import database.connection as connection_module


SCHEMA_PATH = Path(__file__).resolve().parent.parent / "database" / "schema.sql"


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Create a temporary SQLite database and point the app at it."""
    db_path = tmp_path / "test_sams.db"

    connection = sqlite3.connect(db_path)
    connection.execute("PRAGMA foreign_keys = ON;")
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    connection.commit()
    connection.close()

    # Every model calls get_db_connection(), which reads DATABASE_PATH.
    # Patching that module-level constant redirects all queries to the
    # temporary test database for the duration of the test.
    monkeypatch.setattr(connection_module, "DATABASE_PATH", db_path)

    return db_path
