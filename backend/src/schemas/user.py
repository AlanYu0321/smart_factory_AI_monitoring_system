from __future__ import annotations

from dataclasses import dataclass


ROLES = ("operator", "supervisor", "quality_engineer", "manager")


@dataclass(frozen=True)
class UserCreate:
    username: str
    display_name: str
    role: str
    password: str

    def validate(self) -> None:
        if not self.username:
            raise ValueError("username is required")
        if self.role not in ROLES:
            raise ValueError(f"role must be one of {', '.join(ROLES)}")
        if not self.password:
            raise ValueError("password is required")


@dataclass(frozen=True)
class UserRead:
    id: str
    username: str
    display_name: str
    role: str
    is_active: bool
