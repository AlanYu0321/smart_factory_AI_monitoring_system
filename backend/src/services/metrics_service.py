from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
import sqlite3

from schemas.metrics import MetricsSummary


def _parse_window(window: str) -> timedelta:
    if window.endswith("h"):
        return timedelta(hours=int(window[:-1]))
    if window.endswith("d"):
        return timedelta(days=int(window[:-1]))
    return timedelta(hours=1)


class MetricsService:
    def summary(self, conn: sqlite3.Connection, window: str = "1h") -> MetricsSummary:
        end = datetime.now(timezone.utc)
        start = end - _parse_window(window)
        rows = conn.execute(
            """
            SELECT classification, confidence, processing_time_ms, review_state, created_at
            FROM inspection_results
            WHERE created_at >= ? AND created_at <= ?
            """,
            (start.isoformat(), end.isoformat()),
        ).fetchall()
        return self._summary_from_rows(rows, start, end, conn)

    def historical_summary(self, conn: sqlite3.Connection, days: int = 7) -> MetricsSummary:
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=days)
        rows = conn.execute(
            """
            SELECT classification, confidence, processing_time_ms, review_state, created_at
            FROM inspection_results
            WHERE created_at >= ? AND created_at <= ?
            """,
            (start.isoformat(), end.isoformat()),
        ).fetchall()
        return self._summary_from_rows(rows, start, end, conn, include_recommendations=True)

    def _summary_from_rows(
        self,
        rows: list[sqlite3.Row],
        start: datetime,
        end: datetime,
        conn: sqlite3.Connection,
        include_recommendations: bool = False,
    ) -> MetricsSummary:
        throughput = len(rows)
        defective = sum(1 for row in rows if row["classification"] == "defective")
        total_processing = sum(int(row["processing_time_ms"]) for row in rows)
        review_workload = sum(1 for row in rows if row["review_state"] == "review_needed")
        defect_rate = defective / throughput if throughput else 0.0
        avg_processing = total_processing / throughput if throughput else 0.0
        anomalies: list[str] = []
        if throughput >= 3 and defect_rate >= 0.3:
            anomalies.append("Defect rate is elevated for the selected window")
        if throughput >= 3 and avg_processing >= 5000:
            anomalies.append("Average processing time is elevated")
        status_counts = None
        if include_recommendations:
            try:
                rows_status = conn.execute("SELECT status FROM recommendations").fetchall()
                status_counts = dict(Counter(row["status"] for row in rows_status))
            except sqlite3.OperationalError:
                status_counts = {}
        return MetricsSummary(
            window_start=start.isoformat(),
            window_end=end.isoformat(),
            defect_rate=round(defect_rate, 4),
            average_processing_time_ms=round(avg_processing, 2),
            throughput=throughput,
            review_workload=review_workload,
            anomalies=anomalies,
            recommendation_status_counts=status_counts,
        )
