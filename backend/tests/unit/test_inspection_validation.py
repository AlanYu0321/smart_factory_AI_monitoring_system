from datetime import datetime, timedelta, timezone

import pytest

from schemas.inspection import ImageInput, ProductionMetadataInput


def test_image_validation_rejects_missing_content() -> None:
    with pytest.raises(ValueError, match="image content is required"):
        ImageInput("part.png", "image/png", b"").validate(1024)


def test_metadata_validation_rejects_missing_product_id() -> None:
    metadata = ProductionMetadataInput("", "completed", datetime.now(timezone.utc))
    with pytest.raises(ValueError, match="product_id is required"):
        metadata.validate()


def test_metadata_validation_rejects_future_capture_time() -> None:
    metadata = ProductionMetadataInput(
        "P-100",
        "completed",
        datetime.now(timezone.utc) + timedelta(days=1),
    )
    with pytest.raises(ValueError, match="future"):
        metadata.validate()
