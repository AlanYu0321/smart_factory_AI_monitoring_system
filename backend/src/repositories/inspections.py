from __future__ import annotations

from datetime import datetime, timezone
import json
import sqlite3
from uuid import uuid4

from schemas.inspection import InspectionRead, ReviewDecisionInput
from services.image_storage import StoredImage
from services.model_service import DefectPrediction


def create_inspection(
    conn: sqlite3.Connection,
    *,
    image: StoredImage,
    product_id: str,
    production_status: str,
    captured_at: str,
    submitted_by: str,
    line_id: str | None,
    station_id: str | None,
    prediction: DefectPrediction,
    processing_time_ms: int,
    review_state: str,
) -> InspectionRead:
    metadata_id = str(uuid4())
    inspection_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    with conn:
        conn.execute(
            """
            INSERT INTO product_images
                (id, storage_path, original_filename, content_type, size_bytes, checksum, uploaded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                image.id,
                image.storage_path,
                image.original_filename,
                image.content_type,
                image.size_bytes,
                image.checksum,
                image.uploaded_at,
            ),
        )
        conn.execute(
            """
            INSERT INTO production_metadata
                (id, product_id, production_status, line_id, station_id, captured_at, submitted_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (metadata_id, product_id, production_status, line_id, station_id, captured_at, submitted_by),
        )
        conn.execute(
            """
            INSERT INTO inspection_results
                (id, image_id, metadata_id, classification, defect_location, confidence,
                 processing_time_ms, model_version, rationale, review_state, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                inspection_id,
                image.id,
                metadata_id,
                prediction.classification,
                json.dumps(prediction.defect_location) if prediction.defect_location else None,
                prediction.confidence,
                processing_time_ms,
                prediction.model_version,
                prediction.rationale,
                review_state,
                created_at,
            ),
        )
    return get_inspection(conn, inspection_id)


def list_inspections(conn: sqlite3.Connection) -> list[InspectionRead]:
    rows = conn.execute(
        """
        SELECT ir.*, pi.storage_path, pm.product_id, pm.production_status, pm.captured_at
        FROM inspection_results ir
        JOIN product_images pi ON pi.id = ir.image_id
        JOIN production_metadata pm ON pm.id = ir.metadata_id
        ORDER BY ir.created_at DESC
        """
    ).fetchall()
    return [_from_row(row) for row in rows]


def get_inspection(conn: sqlite3.Connection, inspection_id: str) -> InspectionRead:
    row = conn.execute(
        """
        SELECT ir.*, pi.storage_path, pm.product_id, pm.production_status, pm.captured_at
        FROM inspection_results ir
        JOIN product_images pi ON pi.id = ir.image_id
        JOIN production_metadata pm ON pm.id = ir.metadata_id
        WHERE ir.id = ?
        """,
        (inspection_id,),
    ).fetchone()
    if not row:
        raise LookupError("inspection not found")
    return _from_row(row)


def review_inspection(
    conn: sqlite3.Connection,
    inspection_id: str,
    decision: ReviewDecisionInput,
    reviewer_id: str,
) -> InspectionRead:
    decision.validate(("approved", "dismissed"))
    with conn:
        conn.execute(
            """
            UPDATE inspection_results
            SET review_state = ?, reviewed_by = ?, reviewed_at = ?, review_feedback = ?
            WHERE id = ?
            """,
            (
                decision.decision,
                reviewer_id,
                datetime.now(timezone.utc).isoformat(),
                decision.feedback,
                inspection_id,
            ),
        )
    return get_inspection(conn, inspection_id)


def _from_row(row: sqlite3.Row) -> InspectionRead:
    return InspectionRead(
        id=row["id"],
        classification=row["classification"],
        confidence=row["confidence"],
        processing_time_ms=row["processing_time_ms"],
        product_id=row["product_id"],
        production_status=row["production_status"],
        captured_at=row["captured_at"],
        review_state=row["review_state"],
        created_at=row["created_at"],
        image_path=row["storage_path"],
        defect_location=json.loads(row["defect_location"]) if row["defect_location"] else None,
        model_version=row["model_version"],
        rationale=row["rationale"],
    )
