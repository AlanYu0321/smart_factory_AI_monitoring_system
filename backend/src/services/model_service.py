from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DefectPrediction:
    classification: str
    confidence: float
    rationale: str
    model_version: str
    defect_location: dict[str, Any] | None = None


class DeterministicDefectModel:
    model_version = "deterministic-mvp-0.1.0"

    def health(self) -> dict[str, str]:
        return {"status": "ready", "model_version": self.model_version}

    def predict(self, image_content: bytes, filename: str) -> DefectPrediction:
        normalized_name = filename.lower()
        byte_score = sum(image_content[:256]) % 100
        if "defect" in normalized_name or byte_score >= 60:
            return DefectPrediction(
                classification="defective",
                confidence=0.82,
                rationale="MVP adapter detected a high-risk image pattern for defect review.",
                model_version=self.model_version,
                defect_location={"x": 0.35, "y": 0.28, "width": 0.22, "height": 0.18},
            )
        confidence = 0.72 if byte_score >= 45 else 0.91
        return DefectPrediction(
            classification="normal",
            confidence=confidence,
            rationale="MVP adapter found no defect-like pattern above threshold.",
            model_version=self.model_version,
            defect_location=None,
        )
