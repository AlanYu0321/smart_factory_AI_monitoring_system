from __future__ import annotations

from dataclasses import asdict
from time import perf_counter
import sqlite3

from core.config import Settings
from schemas.inspection import ImageInput, InspectionRead, ProductionMetadataInput, ReviewDecisionInput
from services.image_storage import ImageStorageService
from services.model_service import DeterministicDefectModel
from repositories import inspections as inspection_repo


class InspectionService:
    def __init__(
        self,
        settings: Settings,
        image_storage: ImageStorageService | None = None,
        model: DeterministicDefectModel | None = None,
    ):
        self.settings = settings
        self.image_storage = image_storage or ImageStorageService(settings.image_dir)
        self.model = model or DeterministicDefectModel()

    def submit(
        self,
        conn: sqlite3.Connection,
        *,
        image: ImageInput,
        metadata: ProductionMetadataInput,
        submitted_by: str,
    ) -> InspectionRead:
        image.validate(self.settings.max_image_bytes)
        metadata.validate()
        started = perf_counter()
        prediction = self.model.predict(image.content, image.filename)
        if prediction.confidence < self.settings.low_confidence_threshold:
            review_state = "review_needed"
            classification = "review_needed"
            prediction = type(prediction)(
                classification=classification,
                confidence=prediction.confidence,
                rationale=f"{prediction.rationale} Confidence is below review threshold.",
                model_version=prediction.model_version,
                defect_location=prediction.defect_location,
            )
        else:
            review_state = "pending"
        stored = self.image_storage.store(image)
        processing_time_ms = max(1, int((perf_counter() - started) * 1000))
        return inspection_repo.create_inspection(
            conn,
            image=stored,
            product_id=metadata.product_id,
            production_status=metadata.production_status,
            captured_at=metadata.captured_at.isoformat(),
            submitted_by=submitted_by,
            line_id=metadata.line_id,
            station_id=metadata.station_id,
            prediction=prediction,
            processing_time_ms=processing_time_ms,
            review_state=review_state,
        )

    def list(self, conn: sqlite3.Connection) -> list[InspectionRead]:
        return inspection_repo.list_inspections(conn)

    def review(
        self,
        conn: sqlite3.Connection,
        inspection_id: str,
        decision: ReviewDecisionInput,
        reviewer_id: str,
    ) -> InspectionRead:
        return inspection_repo.review_inspection(conn, inspection_id, decision, reviewer_id)


def inspection_to_dict(result: InspectionRead) -> dict[str, object]:
    return asdict(result)
