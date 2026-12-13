# Лабораторная работа № 5
## Тема: Контейнеризация программного компонента системы ИИ с использованием Docker. Подготовка Dockerfile, сборка и запуск контейнера
## Цель работы: Освоить инженерные методы контейнеризации сервисов машинного обучения с использованием Docker. Сформировать навыки подготовки многослойных легковесных образов (Docker-образов), изоляции системных зависимостей, настройки проброса сетевых портов, безопасной конфигурации окружения и устранения проблемы «у меня на компьютере работало».
## Задачи лабораторной работы: 
    • Разработать микросервис инференса на базе FastAPI с эндпоинтами /health и /predict, использующий обученные артефакты из ЛР № 4.
    • Спроектировать многослойный Dockerfile на основе базового образа python:3.11-slim с эффективным кэшированием pip-слоев.
    • Сформировать файл .dockerignore для исключения тяжелых датасетов, виртуального окружения (venv) и кэшей сборки.
    • Выполнить сборку Docker-образа с семантическим тегированием (pump-predictor:v1.4.0) и проверить его размер.
    • Запустить изолированный контейнер с корректным пробросом портов (-p 8000:8000) и протестировать сетевые запросы через curl.
    • Написать автоматический интеграционный тест (Smoke Test) для проверки доступности сервиса внутри контейнера.

## Структура проекта

```text
.
├── .dockerignore              # Исключение venv, data, кэшей и артефактов DVC из контекста сборки
├── Dockerfile                 # Многослойная инструкция сборки образа
├── requirements-docker.txt    # Минимальные фиксированные зависимости для продакшн-инференса
├── app/
│   ├── main.py                # Точка входа FastAPI с lifespan, эндпоинтами /health и /predict
│   ├── inference.py           # Загрузка модели и расчёт сходства Жаккара
│   ├── preprocessing.py       # Нормализация идентификаторов товаров
│   ├── schemas.py             # Pydantic-схемы валидации запросов и ответов
│   └── service.py             # Бизнес-логика фильтрации, сортировки и fallback-правил
├── models/
│   └── ecommerce_model.json   # Обученный артефакт модели (версия ecommerce-bow-v1)
├── scripts/
│   └── train_model.py         # Скрипт генерации датасета и обучения модели
└── tests/
    └── test_container.py      # Интеграционные Smoke-тесты запущенного контейнера
```

## Подготовка артефакта модели

Если файл `models/ecommerce_model.json` отсутствует, сгенерируйте его перед сборкой образа:

```bash
python scripts/train_model.py
```

## Сборка и запуск Docker-контейнера

### 1. Сборка образа с семантическим тегом
*(Если пользователь не добавлен в группу `docker`, используйте `sudo` перед командами)*

```bash
docker build -t ecommerce-recommender:v1.0.0 .
```

### 2. Проверка размера собранного образа

```bash
docker images ecommerce-recommender:v1.0.0
```

### 3. Запуск контейнера в фоновом режиме

```bash
docker run -d -p 8000:8000 --name ecommerce-api ecommerce-recommender:v1.0.0
```
**Ответ:**
``` text
                                                            i Info →   U  In Use
IMAGE                          ID             DISK USAGE   CONTENT SIZE   EXTRA
ecommerce-recommender:v1.0.0   8fd8f132d234        217MB         52.3MB
```

### 4. Просмотр логов и остановка контейнера

```bash
# Просмотр логов
docker logs ecommerce-api

# Остановка и удаление контейнера
docker stop ecommerce-api && docker rm ecommerce-api
```

## Примеры запросов и ответов API

### Проверка работоспособности (`GET /health`)

**Запрос:**
```bash
curl http://localhost:8000/health
```

**Ответ (`200 OK`):**
```json
{
  "status": "ok",
  "model_version": "ecommerce-bow-v1"
}
```

---

### Получение рекомендаций (`POST /predict`)

**Запрос:**
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USR_0042","history":["PROD_001_SMARTPHONE","PROD_004_CASE"]}'
```

**Ответ (`200 OK`):**
```json
{
  "request_id": "a3f8c2d1-94b0-4e12-8a7c-1f2e3d4c5b6a",
  "user_id": "USR_0042",
  "recommendations": [
    {
      "item_id": "PROD_011_SMARTPHONE",
      "score": 0.8
    },
    {
      "item_id": "PROD_014_CASE",
      "score": 0.6
    },
    {
      "item_id": "PROD_003_HEADPHONES",
      "score": 0.5
    }
  ],
  "model_version": "ecommerce-bow-v1",
  "manual_review_required": false
}
```

---

### Проверка валидации некорректного запроса (`POST /predict`)

**Запрос (пустой список `history`):**
```bash
curl -i -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USR_0042","history":[]}'
```

**Ответ (`422 Unprocessable Entity`):**
```json
{
  "detail": [
    {
      "type": "too_short",
      "loc": ["body", "history"],
      "msg": "List should have at least 1 item after validation, not 0",
      "input": []
    }
  ]
}
```

## Запуск интеграционных тестов (Smoke Tests)

При запущенном контейнере выполните:

```bash
pytest tests/test_container.py
```
**Ответ:**
``` text
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-7.4.4, pluggy-1.4.0
rootdir: /home/user/ai-system-e-commerce-recommender
collected 3 items                                                              

tests/test_container.py ...                                              [100%]

============================== 3 passed in 0.08s ===============================
```
