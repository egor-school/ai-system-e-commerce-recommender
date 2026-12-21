import pytest
from fastapi.testclient import TestClient
from src.api import app, get_model, get_limiter
from src.security import verify_token, Client
from src.limiter import MemoryRateLimiter

PAYLOAD = {
    "user_id": "USR_0001",
    "item_id": "PROD_001_SMARTPHONE",
    "price": 15000.0,
    "user_age": 25,
    "category": "electronics",
}
HEADERS = {"Authorization": "Bearer local-test-only"}


class FakeModel:
    version = "test-only"

    def predict_probability(self, req):
        return 0.83


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("APP_DEMO_TOKEN", "local-test-only")
    limiter = MemoryRateLimiter(limit=3)
    app.dependency_overrides[get_model] = lambda: FakeModel()
    app.dependency_overrides[get_limiter] = lambda: limiter
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_success(client):
    r = client.post("/api/v1/predict", json=PAYLOAD, headers=HEADERS)
    assert r.status_code == 200
    body = r.json()
    assert body["prediction"]["purchase_probability"] == 0.83
    assert body["prediction"]["decision"] == "buy"
    assert body["metadata"]["source"] == "ml_model"
    assert body["metadata"]["degraded"] is False
    assert body["trace_id"]


def test_unauthorized(client):
    r = client.post("/api/v1/predict", json=PAYLOAD)
    assert r.status_code == 401
    assert r.headers["www-authenticate"] == "Bearer"


def test_forbidden(client):
    app.dependency_overrides[verify_token] = lambda: Client(client_id="x", can_predict=False)
    try:
        r = client.post("/api/v1/predict", json=PAYLOAD, headers=HEADERS)
        assert r.status_code == 403
    finally:
        app.dependency_overrides.pop(verify_token, None)


def test_invalid_input(client):
    bad = {**PAYLOAD, "price": "bad"}
    r = client.post("/api/v1/predict", json=bad, headers=HEADERS)
    assert r.status_code == 422


def test_limit(client):
    for _ in range(3):
        assert client.post("/api/v1/predict", json=PAYLOAD, headers=HEADERS).status_code == 200
    r = client.post("/api/v1/predict", json=PAYLOAD, headers=HEADERS)
    assert r.status_code == 429
    assert int(r.headers["retry-after"]) >= 1