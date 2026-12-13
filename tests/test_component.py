"""Тесты компонента рекомендаций. Без сети и без веб-сервера."""
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.inference import Recommender
from app.schemas import ModelUnavailableError, PredictionRequest
from app.service import RecommendationService

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "ecommerce_model.json"


@pytest.fixture(scope="module", autouse=True)
def ensure_model():
    """Если модели нет — генерируем её перед запуском тестов."""
    if not MODEL_PATH.exists():
        from scripts.train_model import main as train
        train()
    assert MODEL_PATH.exists()


@pytest.fixture()
def service():
    return RecommendationService()


# Тест 1. Корректный запрос
def test_valid_request(service):
    res = service.recommend(PredictionRequest(
        user_id="user_1",
        history=["PROD_001_SMARTPHONE"]
    ))
    assert res.model_version == service.model_version
    assert isinstance(res.request_id, str) and res.request_id
    assert len(res.recommendations) >= 1
    for r in res.recommendations:
        assert 0.0 <= r.score <= 1.0


# Тест 2. Второй вход -> другое поведение (разные категории)
def test_different_history_different_result(service):
    r1 = service.recommend(PredictionRequest(
        user_id="user_tech",
        history=["PROD_001_SMARTPHONE"]
    ))
    r2 = service.recommend(PredictionRequest(
        user_id="user_gamer",
        history=["PROD_008_CONSOLE"]
    ))

    # Берем только самый первый, самый релевантный товар
    top1 = r1.recommendations[0].item_id
    top2 = r2.recommendations[0].item_id

    # Проверяем, что первый рекомендованный товар для телефона и консоли разный
    assert top1 != top2


# Тест 3. Неверное/пограничное значение
@pytest.mark.parametrize("payload", [
    {"user_id": "u1", "history": []},                  # пустая история
    {"user_id": "", "history": ["PROD_001_SMARTPHONE"]}, # пустой user_id
    {"user_id": "u1", "history": [""]},                # пустой ID внутри истории
])
def test_invalid_input_rejected(payload):
    with pytest.raises(ValidationError):
        PredictionRequest(**payload)


# Тест 4. Сбой модели / отсутствие артефакта
def test_missing_model_raises():
    with pytest.raises(ModelUnavailableError):
        Recommender(model_path=Path("/nonexistent/ecommerce_model.json"))


def test_corrupted_model_raises(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{ not json")
    with pytest.raises(ModelUnavailableError):
        Recommender(model_path=bad)


# Тест 5. Холодный старт -> fallback
def test_cold_start_fallback(service):
    # Неизвестный товар в истории
    res = service.recommend(PredictionRequest(
        user_id="new_user",
        history=["PROD_UNKNOWN_999"]
    ))
    assert res.manual_review_required is False
    assert len(res.recommendations) >= 1

