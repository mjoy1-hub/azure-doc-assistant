from fastapi.testclient import TestClient

from main import app


def test_health_returns_running_commit(monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")

    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "commit": "abc123"}
