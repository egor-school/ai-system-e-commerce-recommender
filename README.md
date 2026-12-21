# Лабораторная работа № 7 — REST API (E-Commerce)

## Запуск
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

$env:APP_DEMO_TOKEN="my-secret-token"
uvicorn src.api:app --host 127.0.0.1 --port 8000
Swagger UI: http://127.0.0.1:8000/docs
Токен: my-secret-token
```
## Тесты
python -m pytest tests/ -v
## Docker
docker build -t ecommerce-api:v1 .
docker run -d -p 8000:8000 --name ecommerce-api -e APP_DEMO_TOKEN=my-secret-token ecommerce-api:v1
