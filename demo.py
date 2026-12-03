"""Демонстрация E-Commerce рекомендательной системы."""
from pydantic import ValidationError
from app.schemas import PredictionRequest
from app.service import RecommendationService

def main() -> None:
    svc = RecommendationService()
    print(f"model_version = {svc.model_version}\n")

    # Сценарий 1: Пользователь смотрит/покупает смартфоны
    req1 = PredictionRequest(
        user_id="user_tech_fan",
        history=["PROD_001_SMARTPHONE", "PROD_004_CASE"]
    )
    print("--- Рекомендации для покупателя электроники ---")
    print(svc.recommend(req1).model_dump_json(indent=2), "\n")

    # Сценарий 2: Пользователь интересуется товарами для дома и игр
    req2 = PredictionRequest(
        user_id="user_gamer",
        history=["PROD_008_CONSOLE"]
    )
    print("--- Рекомендации для геймера ---")
    print(svc.recommend(req2).model_dump_json(indent=2), "\n")

    # Сценарий 3: Холодный старт
    req3 = PredictionRequest(
        user_id="user_new",
        history=["PROD_UNKNOWN_XYZ"]
    )
    print("--- Ручная проверка: холодный старт ---")
    print(svc.recommend(req3).model_dump_json(indent=2), "\n")

    # Сценарий 4: Ошибка валидации
    print("--- Ошибочный вход: пустая история ---")
    try:
        PredictionRequest(user_id="user_err", history=[])
    except ValidationError as e:
        print(f"Ожидаемая ошибка валидации: {e.errors()[0]['msg']}")

if __name__ == "__main__":
    main()
