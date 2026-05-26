from __future__ import annotations

from datetime import datetime
import sqlite3

from api.auth import authorize
from core.config import get_settings
from repositories.security_events import record_security_event
from schemas.inspection import ImageInput, ProductionMetadataInput, ReviewDecisionInput
from services.inspection_service import InspectionService, inspection_to_dict


def submit_inspection(
    conn: sqlite3.Connection,
    token: str,
    *,
    filename: str,
    content_type: str,
    content: bytes,
    product_id: str,
    production_status: str,
    captured_at: datetime,
    line_id: str | None = None,
    station_id: str | None = None,
) -> dict[str, object]:
    principal = authorize(token, "submit_inspection")
    service = InspectionService(get_settings())
    try:
        result = service.submit(
            conn,
            image=ImageInput(filename=filename, content_type=content_type, content=content),
            metadata=ProductionMetadataInput(
                product_id=product_id,
                production_status=production_status,
                captured_at=captured_at,
                line_id=line_id,
                station_id=station_id,
            ),
            submitted_by=principal.user_id,
        )
    except ValueError as exc:
        record_security_event(
            conn,
            "inspection_rejected",
            "inspection",
            "rejected",
            actor_id=principal.user_id,
            details={"reason": str(exc), "product_id": product_id},
        )
        raise
    return inspection_to_dict(result)


def list_inspections(conn: sqlite3.Connection, token: str) -> list[dict[str, object]]:
    authorize(token, "view_inspections")
    return [inspection_to_dict(item) for item in InspectionService(get_settings()).list(conn)]


def review_inspection(
    conn: sqlite3.Connection,
    token: str,
    inspection_id: str,
    decision: str,
    feedback: str | None = None,
) -> dict[str, object]:
    principal = authorize(token, "review_inspection")
    result = InspectionService(get_settings()).review(
        conn,
        inspection_id,
        ReviewDecisionInput(decision=decision, feedback=feedback),
        principal.user_id,
    )
    record_security_event(
        conn,
        "inspection_reviewed",
        "inspection",
        "success",
        actor_id=principal.user_id,
        resource_id=inspection_id,
        details={"decision": decision},
    )
    return inspection_to_dict(result)
