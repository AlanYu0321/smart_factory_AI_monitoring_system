from pathlib import Path


def test_metrics_contract_defines_summary() -> None:
    text = Path("specs/001-factory-ai-monitoring/contracts/openapi.yaml").read_text()
    assert "/metrics/summary:" in text
    assert "MetricsSummary:" in text
    assert "defect_rate" in text
