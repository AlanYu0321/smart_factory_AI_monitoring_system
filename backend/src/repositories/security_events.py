from __future__ import annotations

from datetime import datetime, timezone
import json
import sqlite3
from typing import Any
from uuid import uuid4

from core.logging import sanitize


def record_security_event(
    conn: sqlite3.Connection,
    event_type: str,
    resource_type: str,
    outcome: str,
    *,
    actor_id: str | None = None,
    resource_id: str | None = None,
    details: dict[str, Any] | None = None,
) -> str:
    event_id = str(uuid4())
    with conn:
        conn.execute(
            """
            INSERT INTO security_events
                (id, event_type, actor_id, resource_type, resource_id, outcome, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_id,
                event_type,
                actor_id,
                resource_type,
                resource_id,
                outcome,
                json.dumps(sanitize(details or {}), sort_keys=True),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
    return event_id
