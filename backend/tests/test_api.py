import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Give each test an isolated database and run FastAPI's startup/shutdown hooks.
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_seeded_assets_and_prediction(client):
    assets = client.get("/api/assets")
    assert assets.status_code == 200
    assert len(assets.json()) == 6
    asset_id = assets.json()[0]["id"]

    prediction = client.get(f"/api/assets/{asset_id}/prediction")
    assert prediction.status_code == 200
    assert 0 <= prediction.json()["failure_probability"] <= 1
    assert prediction.json()["risk_level"] in {"Low", "Medium", "High"}


def test_unknown_asset_returns_404(client):
    response = client.get("/api/assets/999999/prediction")
    assert response.status_code == 404


def test_create_asset(client):
    payload = {
        "name": "Test Pump",
        "location": "Test Bay",
        "machine_type": "Pump",
        "temperature_c": 50,
        "vibration_mm_s": 1.2,
        "operating_hours": 100,
        "last_service_days": 10,
    }
    response = client.post("/api/assets", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Pump"
