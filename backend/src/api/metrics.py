from __future__ import annotations

from dataclasses import asdict
import sqlite3

from api.auth import authorize
from services.metrics_service import MetricsService


def get_metrics_summary(conn: sqlite3.Connection, token: str, window: str = "1h") -> dict[str, object]:
    authorize(token, "view_metrics")
    return asdict(MetricsService().summary(conn, window))


def get_historical_metrics(conn: sqlite3.Connection, token: str, days: int = 7) -> dict[str, object]:
    authorize(token, "view_improvement")
    return asdict(MetricsService().historical_summary(conn, days))
