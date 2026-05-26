from __future__ import annotations

from dataclasses import dataclass
import base64
import hashlib
import hmac
import time


ROLE_OPERATOR = "operator"
ROLE_SUPERVISOR = "supervisor"
ROLE_QUALITY_ENGINEER = "quality_engineer"
ROLE_MANAGER = "manager"


ROLE_PERMISSIONS: dict[str, set[str]] = {
    ROLE_OPERATOR: {"submit_inspection", "view_inspections", "review_inspection"},
    ROLE_SUPERVISOR: {
        "view_inspections",
        "review_inspection",
        "view_metrics",
        "generate_recommendation",
        "review_recommendation",
    },
    ROLE_QUALITY_ENGINEER: {
        "view_inspections",
        "review_inspection",
        "view_metrics",
        "generate_recommendation",
        "review_recommendation",
    },
    ROLE_MANAGER: {"view_inspections", "view_metrics", "view_improvement", "review_recommendation"},
}


@dataclass(frozen=True)
class Principal:
    user_id: str
    username: str
    role: str


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    return hmac.compare_digest(hash_password(password), password_hash)


def issue_token(user_id: str, username: str, role: str, secret: str, ttl_minutes: int) -> str:
    expires_at = int(time.time()) + ttl_minutes * 60
    payload = f"{user_id}:{username}:{role}:{expires_at}"
    signature = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(f"{payload}:{signature}".encode()).decode()


def parse_token(token: str, secret: str) -> Principal:
    try:
        decoded = base64.urlsafe_b64decode(token.encode()).decode()
        user_id, username, role, expires_raw, signature = decoded.rsplit(":", 4)
    except Exception as exc:
        raise PermissionError("Invalid token") from exc
    payload = f"{user_id}:{username}:{role}:{expires_raw}"
    expected = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise PermissionError("Invalid token signature")
    if int(expires_raw) < int(time.time()):
        raise PermissionError("Token expired")
    return Principal(user_id=user_id, username=username, role=role)


def require_permission(principal: Principal, permission: str) -> None:
    if permission not in ROLE_PERMISSIONS.get(principal.role, set()):
        raise PermissionError(f"Role {principal.role} is not allowed to {permission}")
