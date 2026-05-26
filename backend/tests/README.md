# Backend Test Notes

Run backend tests with:

```bash
PYTHONPATH=backend/src pytest backend/tests
```

Coverage targets:
- Contract smoke checks against `specs/001-factory-ai-monitoring/contracts/openapi.yaml`
- Unit tests for validation, metrics, and recommendation behavior
- Integration tests for inspection, monitoring, recommendation, and improvement workflows
