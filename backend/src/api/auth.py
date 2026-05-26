from __future__ import annotations

import sqlite3

from core.config import get_settings
from core.security import Principal, issue_token, parse_token, require_permission, verify_password
from repositories.users import get_user_by_username


def login(conn: sqlite3.Connection, username: str, password: str) -> dict[str, str]:
    settings = get_settings()
    user = get_user_by_username(conn, username)
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        raise PermissionError("Invalid credentials")
    return {
        "access_token": issue_token(
            user.id,
            user.username,
            user.role,
            settings.auth_secret,
            settings.token_ttl_minutes,
        ),
        "token_type": "bearer",
        "role": user.role,
    }


def principal_from_token(token: str) -> Principal:
    return parse_token(token, get_settings().auth_secret)


def authorize(token: str, permission: str) -> Principal:
    principal = principal_from_token(token)
    require_permission(principal, permission)
    return principal
