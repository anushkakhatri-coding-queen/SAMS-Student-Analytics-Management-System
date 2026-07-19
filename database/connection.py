"""
Database connection helpers for SAMS.

This file keeps SQLite connection code in one place so routes and models do not
repeat the same setup again and again.
"""

import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "sams.db"


def get_db_connection():
    """Open a SQLite connection configured for the SAMS database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection
