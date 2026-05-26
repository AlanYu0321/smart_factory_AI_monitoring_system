from datetime import datetime, timezone

from core.config import Settings
from repositories.session import connect, initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput
from services.inspection_service import InspectionService
from services.metrics_service import MetricsService


def test_monitoring_workflow_from_seeded_inspections(tmp_path) -> None:
    conn = connect(tmp_path / "factory.db")
    initialize_database(conn)
    settings = Settings("test", tmp_path / "factory.db", tmp_path / "images", 1024, "secret", 60, 0.65, "admin", "admin")
    service = InspectionService(settings)
    for index in range(4):
        service.submit(
            conn,
            image=ImageInput(f"defect-{index}.png", "image/png", b"defect-image"),
            metadata=ProductionMetadataInput(f"P-{index}", "completed", datetime.now(timezone.utc)),
            submitted_by="tester",
        )
    summary = MetricsService().summary(conn, "1h")
    assert summary.throughput == 4
    assert summary.anomalies
