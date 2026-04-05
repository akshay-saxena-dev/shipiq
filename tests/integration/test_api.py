import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services import store

client = TestClient(app)

SAMPLE_PAYLOAD = {
    "cargos": [
        {"id": "C1", "volume": 1234},
        {"id": "C2", "volume": 4352},
        {"id": "C3", "volume": 3321},
        {"id": "C4", "volume": 2456},
        {"id": "C5", "volume": 5123},
        {"id": "C6", "volume": 1879},
        {"id": "C7", "volume": 4987},
        {"id": "C8", "volume": 2050},
        {"id": "C9", "volume": 3678},
        {"id": "C10", "volume": 5432},
    ],
    "tanks": [
        {"id": "T1", "capacity": 1234},
        {"id": "T2", "capacity": 4352},
        {"id": "T3", "capacity": 3321},
        {"id": "T4", "capacity": 2456},
        {"id": "T5", "capacity": 5123},
        {"id": "T6", "capacity": 1879},
        {"id": "T7", "capacity": 4987},
        {"id": "T8", "capacity": 2050},
        {"id": "T9", "capacity": 3678},
        {"id": "T10", "capacity": 5432},
    ],
}


@pytest.fixture(autouse=True)
def clear_store():
    """Reset store before each test to ensure isolation."""
    store.clear()
    yield
    store.clear()


# ── Health ──────────────────────────────────────────────────────────────────

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# ── POST /input ─────────────────────────────────────────────────────────────

def test_submit_input_success():
    response = client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["cargo_count"] == 10
    assert data["tank_count"] == 10


def test_submit_input_empty_cargos():
    response = client.post("/api/v1/input", json={
        "cargos": [],
        "tanks": [{"id": "T1", "capacity": 1000}]
    })
    assert response.status_code == 422


def test_submit_input_duplicate_cargo_ids():
    response = client.post("/api/v1/input", json={
        "cargos": [
            {"id": "C1", "volume": 100},
            {"id": "C1", "volume": 200},
        ],
        "tanks": [{"id": "T1", "capacity": 500}]
    })
    assert response.status_code == 422


def test_submit_input_negative_volume():
    response = client.post("/api/v1/input", json={
        "cargos": [{"id": "C1", "volume": -100}],
        "tanks": [{"id": "T1", "capacity": 500}]
    })
    assert response.status_code == 422


# ── POST /optimize ──────────────────────────────────────────────────────────

def test_optimize_without_input_returns_400():
    response = client.post("/api/v1/optimize")
    assert response.status_code == 400
    assert "input" in response.json()["detail"].lower()


def test_optimize_success():
    client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    response = client.post("/api/v1/optimize")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "result" in data
    assert data["result"]["total_loaded"] > 0
    assert len(data["result"]["allocations"]) > 0


def test_optimize_full_utilization_with_sample_data():
    """Sample data has equal cargo volume and tank capacity — expect 100% utilization."""
    client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    response = client.post("/api/v1/optimize")
    assert response.status_code == 200
    result = response.json()["result"]
    assert result["utilization_percent"] == 100.0
    assert result["total_loaded"] == result["total_tank_capacity"]


# ── GET /results ────────────────────────────────────────────────────────────

def test_results_before_optimize_returns_404():
    response = client.get("/api/v1/results")
    assert response.status_code == 404


def test_results_after_optimize():
    client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    client.post("/api/v1/optimize")
    response = client.get("/api/v1/results")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert len(data["result"]["allocations"]) > 0


def test_results_consistent_after_multiple_gets():
    """Results should be stable — same data returned on repeated GETs."""
    client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    client.post("/api/v1/optimize")
    r1 = client.get("/api/v1/results").json()
    r2 = client.get("/api/v1/results").json()
    assert r1 == r2


# ── DELETE /reset ───────────────────────────────────────────────────────────

def test_reset_clears_store():
    client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    client.post("/api/v1/optimize")
    client.delete("/api/v1/reset")

    assert client.get("/api/v1/results").status_code == 404
    assert client.post("/api/v1/optimize").status_code == 400


# ── Full flow ───────────────────────────────────────────────────────────────

def test_full_happy_path():
    """End-to-end: input → optimize → results."""
    r1 = client.post("/api/v1/input", json=SAMPLE_PAYLOAD)
    assert r1.status_code == 200

    r2 = client.post("/api/v1/optimize")
    assert r2.status_code == 200

    r3 = client.get("/api/v1/results")
    assert r3.status_code == 200

    result = r3.json()["result"]
    assert result["total_loaded"] > 0
    assert result["utilization_percent"] > 0
    assert all(
        a["allocated_volume"] > 0
        for a in result["allocations"]
    )