import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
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
    assert client.get("/api/assets/999999/prediction").status_code == 404


def test_create_asset(client):
    payload = {
        "name": "Test Pump", "location": "Test Bay", "machine_type": "Pump",
        "temperature_c": 50, "vibration_mm_s": 1.2,
        "operating_hours": 100, "last_service_days": 10,
    }
    response = client.post("/api/assets", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Pump"


def test_work_order_status_lifecycle(client):
    assets = client.get("/api/assets").json()
    created = client.post("/api/maintenance", json={
        "asset_id": assets[0]["id"],
        "description": "Inspect hydraulic pressure",
        "priority": "High",
        "due_date": "2026-12-30",
    })
    assert created.status_code == 201
    work_order_id = created.json()["id"]

    in_progress = client.patch(
        f"/api/maintenance/{work_order_id}/status",
        json={"status": "In Progress"},
    )
    assert in_progress.status_code == 200
    assert in_progress.json()["status"] == "In Progress"

    completed = client.patch(
        f"/api/maintenance/{work_order_id}/status",
        json={"status": "Completed"},
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "Completed"

    invalid_transition = client.patch(
        f"/api/maintenance/{work_order_id}/status",
        json={"status": "Open"},
    )
    assert invalid_transition.status_code == 409


def test_work_order_not_found(client):
    response = client.patch(
        "/api/maintenance/99999/status",
        json={"status": "Completed"},
    )
    assert response.status_code == 404


def test_model_metrics_include_classification_report(client):
    metrics = client.get("/api/model/metrics")
    assert metrics.status_code == 200
    for key in ("accuracy", "precision", "recall", "f1_score"):
        assert 0 <= metrics.json()[key] <= 1
    assert len(metrics.json()["confusion_matrix"]) == 2
    assert "synthetic" in metrics.json()["warning"].lower()
