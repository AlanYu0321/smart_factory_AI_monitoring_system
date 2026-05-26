from datetime import datetime, timezone

from core.config import Settings
from repositories.session import connect, initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput
from services.inspection_service import InspectionService
from services.recommendation_service import RecommendationService


def test_recommendation_generation_includes_evidence_and_action(tmp_path) -> None:
    conn = connect(tmp_path / "factory.db")
    initialize_database(conn)
    settings = Settings("test", tmp_path / "factory.db", tmp_path / "images", 1024, "secret", 60, 0.65, "admin", "admin")
    inspections = InspectionService(settings)
    for index in range(4):
        inspections.submit(
            conn,
            image=ImageInput(f"defect-{index}.png", "image/png", b"defect"),
            metadata=ProductionMetadataInput(f"P-{index}", "completed", datetime.now(timezone.utc)),
            submitted_by="tester",
        )
    recommendation = RecommendationService().generate(conn)
    assert recommendation.affected_metric
    assert recommendation.suggested_action
    assert recommendation.status == "review_needed"
