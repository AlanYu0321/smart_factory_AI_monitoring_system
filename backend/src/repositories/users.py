from __future__ import annotations

from datetime import datetime, timezone
import sqlite3
from uuid import uuid4

from core.security import hash_password
from models.user import User
from schemas.user import UserCreate


def create_user(conn: sqlite3.Connection, data: UserCreate) -> User:
    data.validate()
    user = User(
        id=str(uuid4()),
        username=data.username,
        display_name=data.display_name,
        role=data.role,
        password_hash=hash_password(data.password),
        is_active=True,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    with conn:
        conn.execute(
            """
            INSERT INTO users (id, username, display_name, role, password_hash, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user.id,
                user.username,
                user.display_name,
                user.role,
                user.password_hash,
                int(user.is_active),
                user.created_at,
            ),
        )
    return user


def get_user_by_username(conn: sqlite3.Connection, username: str) -> User | None:
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    return _from_row(row) if row else None


def ensure_default_users(conn: sqlite3.Connection, admin_username: str, admin_password: str) -> None:
    if get_user_by_username(conn, admin_username):
        return
    for username, role in (
        (admin_username, "manager"),
        ("operator", "operator"),
        ("supervisor", "supervisor"),
        ("quality", "quality_engineer"),
    ):
        password = admin_password if username == admin_username else username
        create_user(
            conn,
            UserCreate(
                username=username,
                display_name=username.title(),
                role=role,
                password=password,
            ),
        )


def _from_row(row: sqlite3.Row) -> User:
    return User(
        id=row["id"],
        username=row["username"],
        display_name=row["display_name"],
        role=row["role"],
        password_hash=row["password_hash"],
        is_active=bool(row["is_active"]),
        created_at=row["created_at"],
    )
