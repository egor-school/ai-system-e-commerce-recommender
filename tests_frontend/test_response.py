import pytest
from pydantic import ValidationError
from response_validation import ApiResponse

GOOD = {
    "trace_id": "5c9d4220-f74d-4bd2-9540-1b6a8c1b9c74",
    "user_id": "USR_0001",
    "prediction": {"purchase_probability": 0.83, "decision": "buy", "threshold_used": 0.70},
    "metadata": {
        "model_version": "v1",
        "latency_ms": 10.0,
        "timestamp_utc": "2026-11-15T10:00:00Z",
        "source": "ml_model",
        "degraded": False,
    },
}


def test_good():
    r = ApiResponse.model_validate(GOOD)
    assert r.prediction.purchase_probability == 0.83


def test_fallback_ok():
    body = {
        **GOOD,
        "prediction": {"purchase_probability": None, "decision": "manual_check", "threshold_used": 0.70},
        "metadata": {**GOOD["metadata"], "source": "fallback_rule", "degraded": True},
    }
    r = ApiResponse.model_validate(body)
    assert r.prediction.purchase_probability is None


def test_bad_decision():
    body = {
        **GOOD,
        "prediction": {"purchase_probability": 0.83, "decision": "not_buy", "threshold_used": 0.70},
    }
    with pytest.raises(ValidationError):
        ApiResponse.model_validate(body)


def test_nan():
    body = {
        **GOOD,
        "prediction": {"purchase_probability": float("nan"), "decision": "buy", "threshold_used": 0.70},
    }
    with pytest.raises(ValidationError):
        ApiResponse.model_validate(body)