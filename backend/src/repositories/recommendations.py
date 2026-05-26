from __future__ import annotations

from datetime import datetime, timezone
import sqlite3
from uuid import uuid4

from models.recommendation import Recommendation
from schemas.inspection import ReviewDecisionInput


def create_recommendation(
    conn: sqlite3.Connection,
    *,
    title: str,
    message: str,
    affected_metric: str,
    likely_cause: str | None,
    suggested_action: str,
    confidence: float,
    priority: str,
    evidence_window_start: str,
    evidence_window_end: str,
) -> Recommendation:
    item = Recommendation(
        id=str(uuid4()),
        title=title,
        message=message,
        affected_metric=affected_metric,
        likely_cause=likely_cause,
        suggested_action=suggested_action,
        confidence=confidence,
        priority=priority,
        status="review_needed",
        evidence_window_start=evidence_window_start,
        evidence_window_end=evidence_window_end,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
    with conn:
        conn.execute(
            """
            INSERT INTO recommendations
                (id, title, message, affected_metric, likely_cause, suggested_action,
                 confidence, priority, status, evidence_window_start, evidence_window_end, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item.id,
                item.title,
                item.message,
                item.affected_metric,
                item.likely_cause,
                item.suggested_action,
                item.confidence,
                item.priority,
                item.status,
                item.evidence_window_start,
                item.evidence_window_end,
                item.created_at,
            ),
        )
    return item


def list_recommendations(conn: sqlite3.Connection, status: str | None = None) -> list[Recommendation]:
    if status:
        rows = conn.execute(
            "SELECT * FROM recommendations WHERE status = ? ORDER BY created_at DESC",
            (status,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM recommendations ORDER BY created_at DESC").fetchall()
    return [_from_row(row) for row in rows]


def get_recommendation(conn: sqlite3.Connection, recommendation_id: str) -> Recommendation:
    row = conn.execute("SELECT * FROM recommendations WHERE id = ?", (recommendation_id,)).fetchone()
    if not row:
        raise LookupError("recommendation not found")
    return _from_row(row)


def review_recommendation(
    conn: sqlite3.Connection,
    recommendation_id: str,
    decision: ReviewDecisionInput,
    reviewer_id: str,
) -> Recommendation:
    decision.validate(("approved", "dismissed", "follow_up"))
    with conn:
        conn.execute(
            """
            UPDATE recommendations
            SET status = ?, reviewed_by = ?, reviewed_at = ?, feedback = ?
            WHERE id = ?
            """,
            (
                decision.decision,
                reviewer_id,
                datetime.now(timezone.utc).isoformat(),
                decision.feedback,
                recommendation_id,
            ),
        )
    return get_recommendation(conn, recommendation_id)


def _from_row(row: sqlite3.Row) -> Recommendation:
    return Recommendation(
        id=row["id"],
        title=row["title"],
        message=row["message"],
        affected_metric=row["affected_metric"],
        likely_cause=row["likely_cause"],
        suggested_action=row["suggested_action"],
        confidence=row["confidence"],
        priority=row["priority"],
        status=row["status"],
        evidence_window_start=row["evidence_window_start"],
        evidence_window_end=row["evidence_window_end"],
        created_at=row["created_at"],
        reviewed_by=row["reviewed_by"],
        reviewed_at=row["reviewed_at"],
        feedback=row["feedback"],
    )
