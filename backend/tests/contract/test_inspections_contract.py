from pathlib import Path


def test_inspection_contract_defines_submission_history_and_review() -> None:
    text = Path("specs/001-factory-ai-monitoring/contracts/openapi.yaml").read_text()
    assert "post:" in text
    assert "/inspections:" in text
    assert "/inspections/{inspection_id}/review:" in text
    assert "InspectionResult:" in text
