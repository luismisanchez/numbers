"""SQLite schema definitions for EuroDreams data storage."""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "eurodreams.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS draws (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    draw_date TEXT NOT NULL UNIQUE,
    n1 INTEGER NOT NULL CHECK(n1 >= 1 AND n1 <= 40),
    n2 INTEGER NOT NULL CHECK(n2 >= 1 AND n2 <= 40),
    n3 INTEGER NOT NULL CHECK(n3 >= 1 AND n3 <= 40),
    n4 INTEGER NOT NULL CHECK(n4 >= 1 AND n4 <= 40),
    n5 INTEGER NOT NULL CHECK(n5 >= 1 AND n5 <= 40),
    n6 INTEGER NOT NULL CHECK(n6 >= 1 AND n6 <= 40),
    dream INTEGER NOT NULL CHECK(dream >= 1 AND dream <= 5),
    CHECK(n1 < n2 AND n2 < n3 AND n3 < n4 AND n4 < n5 AND n5 < n6)
);

CREATE TABLE IF NOT EXISTS provenance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    parser_version TEXT NOT NULL,
    total_draws INTEGER NOT NULL
);
"""


def get_db_path() -> str:
    """Return the path to the SQLite database file."""
    return DB_PATH


def init_db(db_path: str | None = None) -> sqlite3.Connection:
    """Initialize the database, creating tables if they don't exist.

    Args:
        db_path: Path to the SQLite database file. Defaults to DB_PATH.

    Returns:
        sqlite3.Connection: Connection to the database.
    """
    path = db_path or DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    return conn
