from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_seeded_assets_and_prediction():
    assets = client.get("/api/assets")
    assert assets.status_code == 200 and len(assets.json()) >= 1
    asset_id = assets.json()[0]["id"]
    prediction = client.get(f"/api/assets/{asset_id}/prediction")
    assert prediction.status_code == 200
    assert 0 <= prediction.json()["failure_probability"] <= 1
    assert prediction.json()["risk_level"] in {"Low", "Medium", "High"}

def test_unknown_asset_returns_404():
    assert client.get("/api/assets/999999/prediction").status_code == 404

def test_create_asset():
    payload = {"name":"Test Pump","location":"Test Bay","machine_type":"Pump","temperature_c":50,
               "vibration_mm_s":1.2,"operating_hours":100,"last_service_days":10}
    response = client.post("/api/assets", json=payload)
    assert response.status_code == 201 and response.json()["name"] == "Test Pump"
