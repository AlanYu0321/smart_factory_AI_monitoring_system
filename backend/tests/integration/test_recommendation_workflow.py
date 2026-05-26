from datetime import datetime, timezone

from core.config import Settings
from repositories.session import connect, initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput, ReviewDecisionInput
from services.inspection_service import InspectionService
from services.recommendation_service import RecommendationService


def test_recommendation_review_workflow(tmp_path) -> None:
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
    service = RecommendationService()
    item = service.generate(conn)
    updated = service.review(conn, item.id, ReviewDecisionInput("approved", "ok"), "manager")
    assert updated.status == "approved"
    assert updated.feedback == "ok"
