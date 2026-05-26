from __future__ import annotations

from dataclasses import asdict
import sqlite3

from repositories import recommendations as recommendation_repo
from schemas.inspection import ReviewDecisionInput
from services.metrics_service import MetricsService


class RecommendationService:
    def generate(self, conn: sqlite3.Connection, window: str = "1h"):
        summary = MetricsService().summary(conn, window)
        if summary.defect_rate >= 0.3:
            title = "Defect rate increased"
            message = f"Defect rate is {summary.defect_rate:.0%} in the selected window."
            likely_cause = "Possible machine calibration or material handling issue"
            suggested_action = "Check calibration and review recent defective samples"
            affected_metric = "defect_rate"
            priority = "high"
            confidence = 0.82
        elif summary.average_processing_time_ms >= 5000:
            title = "Processing time is elevated"
            message = f"Average processing time is {summary.average_processing_time_ms:.0f} ms."
            likely_cause = "Possible workflow bottleneck or service slowdown"
            suggested_action = "Review station throughput and image-processing latency"
            affected_metric = "average_processing_time_ms"
            priority = "medium"
            confidence = 0.74
        else:
            title = "No urgent issue detected"
            message = "Current metrics do not show a major spike, but continued monitoring is advised."
            likely_cause = None
            suggested_action = "Continue monitoring and review low-confidence inspections"
            affected_metric = "overall_health"
            priority = "low"
            confidence = 0.62
        return recommendation_repo.create_recommendation(
            conn,
            title=title,
            message=message,
            affected_metric=affected_metric,
            likely_cause=likely_cause,
            suggested_action=suggested_action,
            confidence=confidence,
            priority=priority,
            evidence_window_start=summary.window_start,
            evidence_window_end=summary.window_end,
        )

    def list(self, conn: sqlite3.Connection, status: str | None = None):
        return recommendation_repo.list_recommendations(conn, status)

    def review(
        self,
        conn: sqlite3.Connection,
        recommendation_id: str,
        decision: ReviewDecisionInput,
        reviewer_id: str,
    ):
        return recommendation_repo.review_recommendation(conn, recommendation_id, decision, reviewer_id)


def recommendation_to_dict(item) -> dict[str, object]:
    return asdict(item)
