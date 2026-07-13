from fastapi.testclient import TestClient

from app.main import app
from app.metrics import AppMetrics


client = TestClient(app)


def test_prometheus_exposes_quality_dashboard_metrics():
    response = client.get("/prometheus")

    assert response.status_code == 200
    body = response.text
    assert "ai_agent_quality_score" in body
    assert "ai_agent_keyword_match_total" in body
    assert "ai_agent_policy_match_total" in body
    assert "ai_agent_exception_total" in body
    assert "ai_agent_timeout_total" in body


def test_failure_and_timeout_are_separately_recorded():
    metrics = AppMetrics()

    metrics.record(100, False, "server error")
    metrics.record(1000, False, "timeout", timeout=True)
    snapshot = metrics.snapshot()

    assert snapshot["failed_requests"] == 2
    assert snapshot["exception_total"] == 2
    assert snapshot["timeout_total"] == 1
