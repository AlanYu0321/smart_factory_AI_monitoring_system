from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricsSummary:
    window_start: str
    window_end: str
    defect_rate: float
    average_processing_time_ms: float
    throughput: int
    review_workload: int
    anomalies: list[str]
    recommendation_status_counts: dict[str, int] | None = None
