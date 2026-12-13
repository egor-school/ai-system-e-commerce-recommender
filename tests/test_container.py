import requests

BASE_URL = "http://localhost:8000"


def test_container_health():
    res = requests.get(f"{BASE_URL}/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["model_version"] == "ecommerce-bow-v1"


def test_container_predict():
    payload = {
        "user_id": "USR_0042",
        "history": ["PROD_001_SMARTPHONE", "PROD_004_CASE"],
    }
    res = requests.post(f"{BASE_URL}/predict", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["user_id"] == "USR_0042"
    assert data["model_version"] == "ecommerce-bow-v1"
    assert isinstance(data["recommendations"], list)
    assert len(data["recommendations"]) > 0
    assert 0.0 <= data["recommendations"][0]["score"] <= 1.0


def test_container_validation_error():
    bad_payload = {
        "user_id": "USR_0042",
        "history": [],
    }
    res = requests.post(f"{BASE_URL}/predict", json=bad_payload)
    assert res.status_code == 422

