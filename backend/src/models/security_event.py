from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SecurityEvent:
    id: str
    event_type: str
    actor_id: str | None
    resource_type: str
    resource_id: str | None
    outcome: str
    details: str
    created_at: str
