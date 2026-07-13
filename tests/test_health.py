from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_explains_service_and_evidence_paths():
    response = client.get("/")

    assert response.status_code == 200
    body = response.json()
    assert "품질" in body["purpose"]
    assert body["api_docs"] == "/docs"
    assert body["metrics"] == "/prometheus"

def test_health_ok():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'
