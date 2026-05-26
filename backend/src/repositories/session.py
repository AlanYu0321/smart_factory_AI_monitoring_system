from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

from core.config import get_settings


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    settings = get_settings()
    path = db_path or settings.db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def apply_statements(conn: sqlite3.Connection, statements: Iterable[str]) -> None:
    with conn:
        for statement in statements:
            if statement.strip():
                conn.execute(statement)


def initialize_database(conn: sqlite3.Connection | None = None) -> None:
    owns_connection = conn is None
    connection = conn or connect()
    try:
        migrations_dir = Path(__file__).resolve().parents[2] / "migrations"
        if not migrations_dir.exists():
            return
        for migration in sorted(migrations_dir.glob("*.sql")):
            connection.executescript(migration.read_text())
        connection.commit()
    finally:
        if owns_connection:
            connection.close()
