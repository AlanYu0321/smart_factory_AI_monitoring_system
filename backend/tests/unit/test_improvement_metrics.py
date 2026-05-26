from datetime import datetime, timezone

from core.config import Settings
from repositories.session import connect, initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput
from services.inspection_service import InspectionService
from services.metrics_service import MetricsService
from services.recommendation_service import RecommendationService


def test_historical_summary_includes_recommendation_status_counts(tmp_path) -> None:
    conn = connect(tmp_path / "factory.db")
    initialize_database(conn)
    settings = Settings("test", tmp_path / "factory.db", tmp_path / "images", 1024, "secret", 60, 0.65, "admin", "admin")
    inspections = InspectionService(settings)
    inspections.submit(
        conn,
        image=ImageInput("defect.png", "image/png", b"defect"),
        metadata=ProductionMetadataInput("P-1", "completed", datetime.now(timezone.utc)),
        submitted_by="tester",
    )
    RecommendationService().generate(conn)
    summary = MetricsService().historical_summary(conn, 7)
    assert summary.throughput == 1
    assert summary.recommendation_status_counts == {"review_needed": 1}
