from __future__ import annotations

import sqlite3

from api.auth import authorize
from repositories.security_events import record_security_event
from schemas.inspection import ReviewDecisionInput
from services.recommendation_service import RecommendationService, recommendation_to_dict


def generate_recommendation(conn: sqlite3.Connection, token: str) -> dict[str, object]:
    principal = authorize(token, "generate_recommendation")
    item = RecommendationService().generate(conn)
    record_security_event(
        conn,
        "recommendation_generated",
        "recommendation",
        "success",
        actor_id=principal.user_id,
        resource_id=item.id,
        details={"affected_metric": item.affected_metric},
    )
    return recommendation_to_dict(item)


def list_recommendations(
    conn: sqlite3.Connection,
    token: str,
    status: str | None = None,
) -> list[dict[str, object]]:
    authorize(token, "view_metrics")
    return [recommendation_to_dict(item) for item in RecommendationService().list(conn, status)]


def review_recommendation(
    conn: sqlite3.Connection,
    token: str,
    recommendation_id: str,
    decision: str,
    feedback: str | None = None,
) -> dict[str, object]:
    principal = authorize(token, "review_recommendation")
    item = RecommendationService().review(
        conn,
        recommendation_id,
        ReviewDecisionInput(decision=decision, feedback=feedback),
        principal.user_id,
    )
    record_security_event(
        conn,
        "recommendation_reviewed",
        "recommendation",
        "success",
        actor_id=principal.user_id,
        resource_id=recommendation_id,
        details={"decision": decision},
    )
    return recommendation_to_dict(item)
