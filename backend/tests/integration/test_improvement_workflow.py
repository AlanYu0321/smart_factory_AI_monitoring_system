from datetime import datetime, timezone

from core.config import Settings
from repositories.session import connect, initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput, ReviewDecisionInput
from services.inspection_service import InspectionService
from services.metrics_service import MetricsService
from services.recommendation_service import RecommendationService


def test_manager_improvement_workflow(tmp_path) -> None:
    conn = connect(tmp_path / "factory.db")
    initialize_database(conn)
    settings = Settings("test", tmp_path / "factory.db", tmp_path / "images", 1024, "secret", 60, 0.65, "admin", "admin")
    inspections = InspectionService(settings)
    for index in range(2):
        inspections.submit(
            conn,
            image=ImageInput(f"part-{index}.png", "image/png", b"normal"),
            metadata=ProductionMetadataInput(f"P-{index}", "completed", datetime.now(timezone.utc)),
            submitted_by="tester",
        )
    recommendations = RecommendationService()
    item = recommendations.generate(conn)
    recommendations.review(conn, item.id, ReviewDecisionInput("dismissed"), "manager")
    summary = MetricsService().historical_summary(conn, 7)
    assert summary.throughput == 2
    assert summary.recommendation_status_counts == {"dismissed": 1}
