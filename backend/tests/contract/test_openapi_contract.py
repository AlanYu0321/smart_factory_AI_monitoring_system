from pathlib import Path


def test_openapi_contract_exists_and_contains_core_paths() -> None:
    contract = Path("specs/001-factory-ai-monitoring/contracts/openapi.yaml")
    text = contract.read_text()
    for path in (
        "/health",
        "/auth/login",
        "/inspections",
        "/metrics/summary",
        "/recommendations",
    ):
        assert path in text
