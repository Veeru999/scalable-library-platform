import os
import sqlite3
from pathlib import Path
from typing import Generator

# Resolve project root directory dynamically so paths work on Mac, Linux, and CI
BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = BASE_DIR / "database" / "library.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
SEED_PATH = BASE_DIR / "database" / "seed.sql"

DATABASE_PATH = os.getenv("DATABASE_PATH", str(DEFAULT_DB_PATH))


def get_connection() -> sqlite3.Connection:
    """Create a SQLite connection with foreign keys enabled and dict-like row access."""
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    """Initialize the SQLite database from schema.sql and seed.sql if not already created."""
    db_file = Path(DATABASE_PATH)
    is_new_db = not db_file.exists() or db_file.stat().st_size == 0

    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()

    try:
        if is_new_db:
            if SCHEMA_PATH.exists():
                conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
            if SEED_PATH.exists():
                conn.executescript(SEED_PATH.read_text(encoding="utf-8"))
            conn.commit()
    finally:
        conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """FastAPI dependency that yields a database connection per request and closes it safely."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
