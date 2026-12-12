from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["app_name"] == "TractorHub"


def test_emi_calculator():
    resp = client.post(
        "/api/v1/calculators/emi",
        json={
            "principal_inr": 500000,
            "annual_interest_rate": 10.5,
            "tenure_months": 48,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["monthly_emi_inr"] > 0
    assert data["total_repayment_inr"] > data["principal_inr"]
    assert "Estimate only" in data["disclaimer"]


def test_running_cost_calculator():
    resp = client.post(
        "/api/v1/calculators/running-cost",
        json={
            "fuel_consumption_liters_per_hour": 4.5,
            "diesel_price_per_liter_inr": 95,
            "hours_per_year": 800,
            "annual_maintenance_inr": 25000,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_annual_cost_inr"] == 367000.0


def test_protected_endpoints_require_auth():
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/ownership/tractors").status_code == 401
    assert client.get("/api/v1/chat/conversations").status_code == 401
    assert client.get("/api/v1/admin/stats").status_code == 401
