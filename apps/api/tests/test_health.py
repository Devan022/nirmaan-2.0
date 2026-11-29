from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok() -> None:
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_public_api_health_returns_ok() -> None:
    response = TestClient(app).get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_hides_database_failures(monkeypatch) -> None:
    monkeypatch.setattr("app.main.database_is_ready", lambda: False)

    response = TestClient(app).get("/readyz")

    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}

    public_response = TestClient(app).get("/api/readyz")

    assert public_response.status_code == 503
    assert public_response.json() == {"status": "unavailable"}
