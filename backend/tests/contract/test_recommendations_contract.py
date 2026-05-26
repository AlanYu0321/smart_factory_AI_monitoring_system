from pathlib import Path


def test_recommendations_contract_defines_generation_list_and_review() -> None:
    text = Path("specs/001-factory-ai-monitoring/contracts/openapi.yaml").read_text()
    assert "/recommendations:" in text
    assert "/recommendations/{recommendation_id}/review:" in text
    assert "Recommendation:" in text
