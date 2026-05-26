from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    environment: str
    db_path: Path
    image_dir: Path
    max_image_bytes: int
    auth_secret: str
    token_ttl_minutes: int
    low_confidence_threshold: float
    default_admin_username: str
    default_admin_password: str


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer") from exc


def _float_env(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number") from exc


def get_settings() -> Settings:
    settings = Settings(
        environment=os.getenv("SMART_FACTORY_ENV", "local"),
        db_path=Path(os.getenv("SMART_FACTORY_DB_PATH", "data/smart_factory.db")),
        image_dir=Path(os.getenv("SMART_FACTORY_IMAGE_DIR", "data/images")),
        max_image_bytes=_int_env("SMART_FACTORY_MAX_IMAGE_BYTES", 5 * 1024 * 1024),
        auth_secret=os.getenv("SMART_FACTORY_AUTH_SECRET", "local-development-secret"),
        token_ttl_minutes=_int_env("SMART_FACTORY_ACCESS_TOKEN_TTL_MINUTES", 480),
        low_confidence_threshold=_float_env("SMART_FACTORY_LOW_CONFIDENCE_THRESHOLD", 0.65),
        default_admin_username=os.getenv("SMART_FACTORY_DEFAULT_ADMIN_USERNAME", "admin"),
        default_admin_password=os.getenv("SMART_FACTORY_DEFAULT_ADMIN_PASSWORD", "admin"),
    )
    if not 0 <= settings.low_confidence_threshold <= 1:
        raise ValueError("SMART_FACTORY_LOW_CONFIDENCE_THRESHOLD must be between 0 and 1")
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    settings.image_dir.mkdir(parents=True, exist_ok=True)
    return settings
