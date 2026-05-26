from datetime import datetime, timezone

from core.config import Settings
from repositories.session import connect, initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput
from services.inspection_service import InspectionService
from services.metrics_service import MetricsService


def test_metrics_service_calculates_summary(tmp_path) -> None:
    conn = connect(tmp_path / "factory.db")
    initialize_database(conn)
    settings = Settings("test", tmp_path / "factory.db", tmp_path / "images", 1024, "secret", 60, 0.65, "admin", "admin")
    inspection_service = InspectionService(settings)
    for name in ("defect-1.png", "normal-1.png", "normal-2.png"):
        inspection_service.submit(
            conn,
            image=ImageInput(name, "image/png", name.encode()),
            metadata=ProductionMetadataInput(name, "completed", datetime.now(timezone.utc)),
            submitted_by="tester",
        )
    summary = MetricsService().summary(conn, "1h")
    assert summary.throughput == 3
    assert summary.defect_rate >= 0
    assert summary.average_processing_time_ms >= 1
