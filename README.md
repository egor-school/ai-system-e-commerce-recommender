# E-Commerce Inference API (Лабораторная работа № 6)

![ML CI/CD Pipeline](https://github.com)

Сервис инференса на базе **FastAPI** для оценки вероятности покупки товара в магазине электроники с автоматизированным CI/CD-пайплайном в **GitHub Actions**, структурированным JSON-логированием, сквозным `trace_id` и механизмом отказоустойчивости (Fallback).

## Запуск и проверка

### 1. Запуск автотестов
```bash
pytest tests/ -v
```

### 2. Локальный запуск сервиса
```bash
APP_DEMO_TOKEN="demo-token" venv/bin/python -m uvicorn src.api:app --host 0.0.0.0 --port 8000
```
Интерактивная документация Swagger UI доступна по адресу: `http://localhost:8000/docs`.

### 3. Пример запроса (`POST /api/v1/predict`)
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Authorization: Bearer demo-token" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR_0001",
    "item_id": "PROD_001_SMARTPHONE",
    "price": 15000.0,
    "user_age": 25,
    "category": "electronics"
  }'
```
