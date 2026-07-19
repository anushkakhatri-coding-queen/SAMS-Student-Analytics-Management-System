"""
Initialize the SAMS SQLite database.

Run from the SAMS project folder:
    python database/init_db.py

Run with sample data:
    python database/init_db.py --seed
"""

import argparse
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "sams.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
SEED_PATH = BASE_DIR / "seed_data.sql"


def read_sql_file(file_path):
    """Read a SQL file and return its text content."""
    return file_path.read_text(encoding="utf-8")


def run_sql_script(connection, sql_path):
    """Run all SQL statements from one SQL script file."""
    sql_script = read_sql_file(sql_path)
    connection.executescript(sql_script)


def initialize_database(include_seed_data=False):
    """Create the SQLite database and optionally insert sample data."""
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON;")
        run_sql_script(connection, SCHEMA_PATH)

        if include_seed_data:
            run_sql_script(connection, SEED_PATH)

    return DATABASE_PATH


def parse_arguments():
    """Read command-line options provided by the user."""
    parser = argparse.ArgumentParser(description="Initialize the SAMS database.")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Insert sample students, courses, marks, and attendance records.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    created_database_path = initialize_database(include_seed_data=args.seed)
    print(f"Database ready: {created_database_path}")
