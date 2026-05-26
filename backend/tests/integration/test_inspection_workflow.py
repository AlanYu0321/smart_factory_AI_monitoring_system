from datetime import datetime, timezone

import pytest

from core.config import Settings
from repositories.session import initialize_database
from schemas.inspection import ImageInput, ProductionMetadataInput
from services.inspection_service import InspectionService
from repositories.session import connect


def test_valid_and_invalid_inspection_workflow(tmp_path) -> None:
    db_path = tmp_path / "factory.db"
    image_dir = tmp_path / "images"
    conn = connect(db_path)
    initialize_database(conn)
    settings = Settings("test", db_path, image_dir, 1024, "secret", 60, 0.65, "admin", "admin")
    service = InspectionService(settings)

    result = service.submit(
        conn,
        image=ImageInput("normal.png", "image/png", b"normal-image"),
        metadata=ProductionMetadataInput("P-1", "completed", datetime.now(timezone.utc)),
        submitted_by="tester",
    )
    assert result.product_id == "P-1"
    assert result.classification in {"normal", "defective", "review_needed"}

    with pytest.raises(ValueError):
      service.submit(
          conn,
          image=ImageInput("bad.txt", "text/plain", b"bad"),
          metadata=ProductionMetadataInput("P-2", "completed", datetime.now(timezone.utc)),
          submitted_by="tester",
      )
