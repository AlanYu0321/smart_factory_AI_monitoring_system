from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from uuid import uuid4

from schemas.inspection import ImageInput


@dataclass(frozen=True)
class StoredImage:
    id: str
    storage_path: str
    original_filename: str
    content_type: str
    size_bytes: int
    checksum: str
    uploaded_at: str


class ImageStorageService:
    def __init__(self, image_dir: Path):
        self.image_dir = image_dir
        self.image_dir.mkdir(parents=True, exist_ok=True)

    def store(self, image: ImageInput) -> StoredImage:
        checksum = hashlib.sha256(image.content).hexdigest()
        image_id = str(uuid4())
        suffix = Path(image.filename).suffix.lower() or ".bin"
        target = self.image_dir / f"{image_id}{suffix}"
        target.write_bytes(image.content)
        return StoredImage(
            id=image_id,
            storage_path=str(target),
            original_filename=image.filename,
            content_type=image.content_type,
            size_bytes=len(image.content),
            checksum=checksum,
            uploaded_at=datetime.now(timezone.utc).isoformat(),
        )
