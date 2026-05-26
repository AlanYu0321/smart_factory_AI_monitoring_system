from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProductImage:
    id: str
    storage_path: str
    original_filename: str
    content_type: str
    size_bytes: int
    checksum: str
    uploaded_at: str


@dataclass(frozen=True)
class ProductionMetadata:
    id: str
    product_id: str
    production_status: str
    line_id: str | None
    station_id: str | None
    captured_at: str
    submitted_by: str


@dataclass(frozen=True)
class InspectionResult:
    id: str
    image_id: str
    metadata_id: str
    classification: str
    confidence: float
    processing_time_ms: int
    model_version: str
    rationale: str
    review_state: str
    created_at: str
    defect_location: str | None = None
    reviewed_by: str | None = None
    reviewed_at: str | None = None
    review_feedback: str | None = None
