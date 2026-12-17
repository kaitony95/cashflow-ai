from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)

def test_01_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "cashflow-api",
    }

def test_02_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["version"] == "0.2.0"
