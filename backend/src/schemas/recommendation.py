from __future__ import annotations

from dataclasses import dataclass


RECOMMENDATION_STATUSES = ("review_needed", "approved", "dismissed", "follow_up")


@dataclass(frozen=True)
class RecommendationRead:
    id: str
    title: str
    message: str
    affected_metric: str
    suggested_action: str
    confidence: float
    priority: str
    status: str
    created_at: str
    likely_cause: str | None = None
    feedback: str | None = None
