from __future__ import annotations

from datetime import datetime
from email.parser import BytesParser
from email.policy import default
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from api import auth, inspections, metrics, recommendations
from core.config import get_settings
from core.logging import configure_logging
from repositories.session import connect, initialize_database
from repositories.users import ensure_default_users


ROUTES = {
    "GET /health": health if "health" in globals() else None,
    "POST /auth/login": "api.auth.login",
    "POST /inspections": "api.inspections.submit_inspection",
    "GET /inspections": "api.inspections.list_inspections",
    "POST /inspections/{inspection_id}/review": "api.inspections.review_inspection",
    "GET /metrics/summary": "api.metrics.get_metrics_summary",
    "POST /recommendations": "api.recommendations.generate_recommendation",
    "GET /recommendations": "api.recommendations.list_recommendations",
    "POST /recommendations/{recommendation_id}/review": "api.recommendations.review_recommendation",
}


def bootstrap() -> None:
    settings = get_settings()
    configure_logging()
    conn = connect(settings.db_path)
    try:
        initialize_database(conn)
        ensure_default_users(conn, settings.default_admin_username, settings.default_admin_password)
    finally:
        conn.close()


def health() -> dict[str, object]:
    settings = get_settings()
    return {
        "status": "ok",
        "environment": settings.environment,
        "model_service": "ready",
        "recommendation_service": "ready",
    }


ROUTES["GET /health"] = health


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: object) -> None:
    body = json.dumps(payload, default=str).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _token(handler: BaseHTTPRequestHandler) -> str:
    value = handler.headers.get("Authorization", "")
    if value.lower().startswith("bearer "):
        return value.split(" ", 1)[1]
    raise PermissionError("Authorization bearer token is required")


def _parse_json(handler: BaseHTTPRequestHandler) -> dict[str, object]:
    length = int(handler.headers.get("Content-Length", "0"))
    if not length:
        return {}
    return json.loads(handler.rfile.read(length).decode("utf-8"))


def _parse_multipart(handler: BaseHTTPRequestHandler) -> tuple[dict[str, str], tuple[str, str, bytes]]:
    content_type = handler.headers.get("Content-Type", "")
    length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(length)
    message = BytesParser(policy=default).parsebytes(
        f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8") + raw
    )
    fields: dict[str, str] = {}
    file_part: tuple[str, str, bytes] | None = None
    for part in message.iter_parts():
        name = part.get_param("name", header="content-disposition")
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename:
            file_part = (filename, part.get_content_type(), payload)
        elif name:
            fields[name] = payload.decode("utf-8")
    if not file_part:
        raise ValueError("image file is required")
    return fields, file_part


class SmartFactoryHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self) -> None:
        _json_response(self, 204, {})

    def do_GET(self) -> None:
        try:
            parsed = urlparse(self.path)
            conn = connect()
            try:
                if parsed.path == "/health":
                    _json_response(self, 200, health())
                elif parsed.path == "/inspections":
                    _json_response(self, 200, inspections.list_inspections(conn, _token(self)))
                elif parsed.path == "/metrics/summary":
                    query = parse_qs(parsed.query)
                    _json_response(
                        self,
                        200,
                        metrics.get_metrics_summary(conn, _token(self), query.get("window", ["1h"])[0]),
                    )
                elif parsed.path == "/recommendations":
                    query = parse_qs(parsed.query)
                    _json_response(
                        self,
                        200,
                        recommendations.list_recommendations(conn, _token(self), query.get("status", [None])[0]),
                    )
                else:
                    _json_response(self, 404, {"error": "not found"})
            finally:
                conn.close()
        except Exception as exc:
            _json_response(self, 400, {"error": str(exc)})

    def do_POST(self) -> None:
        try:
            conn = connect()
            try:
                parsed = urlparse(self.path)
                if parsed.path == "/auth/login":
                    payload = _parse_json(self)
                    _json_response(self, 200, auth.login(conn, str(payload["username"]), str(payload["password"])))
                elif parsed.path == "/inspections":
                    fields, file_part = _parse_multipart(self)
                    filename, content_type, content = file_part
                    captured_at = datetime.fromisoformat(fields["captured_at"])
                    _json_response(
                        self,
                        201,
                        inspections.submit_inspection(
                            conn,
                            _token(self),
                            filename=filename,
                            content_type=content_type,
                            content=content,
                            product_id=fields["product_id"],
                            production_status=fields["production_status"],
                            captured_at=captured_at,
                            line_id=fields.get("line_id"),
                            station_id=fields.get("station_id"),
                        ),
                    )
                elif parsed.path == "/recommendations":
                    _json_response(self, 201, recommendations.generate_recommendation(conn, _token(self)))
                elif parsed.path.endswith("/review") and parsed.path.startswith("/inspections/"):
                    payload = _parse_json(self)
                    inspection_id = parsed.path.split("/")[2]
                    _json_response(
                        self,
                        200,
                        inspections.review_inspection(
                            conn,
                            _token(self),
                            inspection_id,
                            str(payload["decision"]),
                            payload.get("feedback") if isinstance(payload.get("feedback"), str) else None,
                        ),
                    )
                elif parsed.path.endswith("/review") and parsed.path.startswith("/recommendations/"):
                    payload = _parse_json(self)
                    recommendation_id = parsed.path.split("/")[2]
                    _json_response(
                        self,
                        200,
                        recommendations.review_recommendation(
                            conn,
                            _token(self),
                            recommendation_id,
                            str(payload["decision"]),
                            payload.get("feedback") if isinstance(payload.get("feedback"), str) else None,
                        ),
                    )
                else:
                    _json_response(self, 404, {"error": "not found"})
            finally:
                conn.close()
        except Exception as exc:
            _json_response(self, 400, {"error": str(exc)})


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    bootstrap()
    ThreadingHTTPServer((host, port), SmartFactoryHandler).serve_forever()


if __name__ == "__main__":
    run_server()
