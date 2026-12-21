import pytest
from fastapi.testclient import TestClient
from src.api import app, get_model, get_limiter
from src.limiter import MemoryRateLimiter

PAYLOAD = {
    "user_id": "USR_0001",
    "item_id": "PROD_001_SMARTPHONE",
    "price": 15000.0,
    "user_age": 25,
    "category": "electronics",
}
HEADERS = {"Authorization": "Bearer local-test-only"}


class RaisingModel:
    version = "test-only"

    def predict_probability(self, req):
        raise RuntimeError("model failure")


def test_fallback_when_model_none(monkeypatch):
    monkeypatch.setenv("APP_DEMO_TOKEN", "local-test-only")
    limiter = MemoryRateLimiter(limit=3)
    app.dependency_overrides[get_model] = lambda: None
    app.dependency_overrides[get_limiter] = lambda: limiter
    with TestClient(app) as c:
        r = c.post("/api/v1/predict", json=PAYLOAD, headers=HEADERS)
        assert r.status_code == 200
        body = r.json()
        assert body["metadata"]["source"] == "fallback_rule"
        assert body["metadata"]["degraded"] is True
        assert body["prediction"]["decision"] == "manual_check"
        assert body["prediction"]["purchase_probability"] is None
    app.dependency_overrides.clear()


def test_model_exception_returns_503(monkeypatch):
    monkeypatch.setenv("APP_DEMO_TOKEN", "local-test-only")
    limiter = MemoryRateLimiter(limit=3)
    app.dependency_overrides[get_model] = lambda: RaisingModel()
    app.dependency_overrides[get_limiter] = lambda: limiter
    with TestClient(app) as c:
        r = c.post("/api/v1/predict", json=PAYLOAD, headers=HEADERS)
        assert r.status_code == 503
        assert "trace_id" in r.json()["detail"] if isinstance(r.json().get("detail"), dict) else True
    app.dependency_overrides.clear()