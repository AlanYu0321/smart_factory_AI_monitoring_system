from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OperationalMetric:
    id: str
    metric_name: str
    value: float
    unit: str
    window_start: str
    window_end: str
    line_id: str | None
    station_id: str | None
    created_at: str
