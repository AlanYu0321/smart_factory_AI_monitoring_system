from __future__ import annotations

import json
import logging
from typing import Any


SENSITIVE_KEYS = {"password", "token", "access_token", "authorization", "secret"}


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")


def sanitize(details: dict[str, Any]) -> dict[str, Any]:
    clean: dict[str, Any] = {}
    for key, value in details.items():
        if key.lower() in SENSITIVE_KEYS:
            clean[key] = "[REDACTED]"
        else:
            clean[key] = value
    return clean


def log_event(event_type: str, **details: Any) -> None:
    logging.getLogger("smart_factory").info(
        json.dumps({"event_type": event_type, **sanitize(details)}, sort_keys=True)
    )
