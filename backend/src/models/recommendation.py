from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Recommendation:
    id: str
    title: str
    message: str
    affected_metric: str
    likely_cause: str | None
    suggested_action: str
    confidence: float
    priority: str
    status: str
    evidence_window_start: str
    evidence_window_end: str
    created_at: str
    reviewed_by: str | None = None
    reviewed_at: str | None = None
    feedback: str | None = None
