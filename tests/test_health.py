"""The app starts and answers its health check."""

from fastapi.testclient import TestClient

from vingrade.web.app import app


def test_health_reports_ok() -> None:
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "wrong on purpose"}
