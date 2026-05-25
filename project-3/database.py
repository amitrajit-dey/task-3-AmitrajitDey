import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")


def get_db_connection():
    """
    Returns a connection to the SQLite database.
    row_factory = sqlite3.Row allows dict-like row access.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Enforce foreign key constraints (good practice)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """
    Initializes the database and creates tables if they don't exist.
    Schema enforces:
      - PRIMARY KEY      → unique identity per row
      - NOT NULL         → critical fields must always be present
      - UNIQUE           → no duplicate emails
      - CHECK            → age must be >= 18 (data integrity at schema level)
      - DEFAULT          → sensible fallbacks
    """
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id         INTEGER  PRIMARY KEY AUTOINCREMENT,
            name       TEXT     NOT NULL,
            email      TEXT     NOT NULL UNIQUE,
            age        INTEGER  NOT NULL CHECK(age >= 18),
            role       TEXT     NOT NULL DEFAULT 'user',
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialized — users table ready.")
