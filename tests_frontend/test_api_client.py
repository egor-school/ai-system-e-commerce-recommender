import pytest
import requests
from api_client import request_prediction, ApiClientError

PAYLOAD = {
    "user_id": "USR_0001",
    "item_id": "PROD_001_SMARTPHONE",
    "price": 15000.0,
    "user_age": 25,
    "category": "electronics",
}
BODY = {
    "trace_id": "5c9d4220-f74d-4bd2-9540-1b6a8c1b9c74",
    "user_id": "USR_0001",
    "prediction": {"purchase_probability": 0.83, "decision": "buy", "threshold_used": 0.70},
    "metadata": {
        "model_version": "test-only",
        "latency_ms": 10.0,
        "timestamp_utc": "2026-11-15T10:00:00Z",
        "source": "ml_model",
        "degraded": False,
    },
}


class Response:
    def __init__(self, code=200, body=None, headers=None):
        self.status_code = code
        self.body = body
        self.headers = headers or {}

    def json(self):
        return self.body


def test_success(monkeypatch):
    monkeypatch.setattr(requests, "post", lambda *a, **k: Response(body=BODY))
    r = request_prediction("http://test", "local-test-only", PAYLOAD)
    assert r.metadata.source == "ml_model"


@pytest.mark.parametrize("code", [401, 403, 429, 503])
def test_http_error(monkeypatch, code):
    monkeypatch.setattr(requests, "post", lambda *a, **k: Response(code, headers={"Retry-After": "7"}))
    with pytest.raises(ApiClientError) as info:
        request_prediction("http://test", "local-test-only", PAYLOAD)
    assert info.value.code == str(code)
    if code == 429:
        assert info.value.retry_after == "7"


def test_timeout(monkeypatch):
    def fail(*a, **k):
        raise requests.Timeout()

    monkeypatch.setattr(requests, "post", fail)
    with pytest.raises(ApiClientError) as info:
        request_prediction("http://test", "local-test-only", PAYLOAD)
    assert info.value.code == "timeout"


def test_broken_contract(monkeypatch):
    monkeypatch.setattr(requests, "post", lambda *a, **k: Response(body={"unexpected": True}))
    with pytest.raises(ApiClientError) as info:
        request_prediction("http://test", "local-test-only", PAYLOAD)
    assert info.value.code == "contract"