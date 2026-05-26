from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


CLASSIFICATIONS = ("normal", "defective", "review_needed")
REVIEW_STATES = ("pending", "review_needed", "approved", "dismissed")


@dataclass(frozen=True)
class ProductionMetadataInput:
    product_id: str
    production_status: str
    captured_at: datetime
    line_id: str | None = None
    station_id: str | None = None

    def validate(self) -> None:
        if not self.product_id:
            raise ValueError("product_id is required")
        if not self.production_status:
            raise ValueError("production_status is required")
        now = datetime.now(timezone.utc)
        captured = self.captured_at
        if captured.tzinfo is None:
            captured = captured.replace(tzinfo=timezone.utc)
        if captured > now + timedelta(seconds=5):
            raise ValueError("captured_at cannot be in the future")


@dataclass(frozen=True)
class ImageInput:
    filename: str
    content_type: str
    content: bytes

    def validate(self, max_image_bytes: int) -> None:
        if not self.content:
            raise ValueError("image content is required")
        if len(self.content) > max_image_bytes:
            raise ValueError("image exceeds maximum size")
        if self.content_type not in {"image/jpeg", "image/png", "image/webp", "application/octet-stream"}:
            raise ValueError("unsupported image content type")
        suffix = Path(self.filename).suffix.lower()
        if suffix and suffix not in {".jpg", ".jpeg", ".png", ".webp", ".bin"}:
            raise ValueError("unsupported image extension")


@dataclass(frozen=True)
class InspectionRead:
    id: str
    classification: str
    confidence: float
    processing_time_ms: int
    product_id: str
    production_status: str
    captured_at: str
    review_state: str
    created_at: str
    image_path: str
    defect_location: dict[str, Any] | None = None
    model_version: str | None = None
    rationale: str | None = None


@dataclass(frozen=True)
class ReviewDecisionInput:
    decision: str
    feedback: str | None = None

    def validate(self, allowed: tuple[str, ...] = ("approved", "dismissed", "follow_up")) -> None:
        if self.decision not in allowed:
            raise ValueError(f"decision must be one of {', '.join(allowed)}")
