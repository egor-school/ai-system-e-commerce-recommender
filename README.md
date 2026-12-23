
### Необходимое ПО для запуска:
- Python 3.11+
### Зависимости для Python:
- pydantic
- pandera
- numpy
- jsom
- pathlib
- uuid
- datetime
- typing
- fastapi  
- uvicorn  
- pytest  
- httpx  
- httpx2  
- requests  
- pandas  
- scikit-learn  
- joblib    
- dvc  
- mlflow  
- pyarrow  
- matplotlib  
- streamlit

#### При использовании команд установки и запуска ниже используется docker, который автоматически подгружает все необходимое для запуска проекта.
### Команды установки и запуска

``` bash
# === linux (debian/ubuntu) ===
# 1. Обновление списка пакетов и установка Git, Python 3 и модуля виртуальных окружений
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv curl

# Проверка версий
git --version
python3 --version

# 2. Установка Docker (официальный скрипт установки)
curl -fsSL https://docker.com -o get-docker.sh
sudo sh get-docker.sh
rm get-docker.sh

# Добавление текущего пользователя в группу docker (чтобы запускать без sudo)
sudo usermod -aG docker $USER
newgrp docker

# Проверка работы Docker
docker --version

# 3. Клонирование репозитория и переход в папку проекта
git clone https://github.com
cd ai-system-e-commerce-recommender

# 4. Создание и активация виртуального окружения
python3 -m venv venv
source venv/bin/activate

# 5. Установка зависимостей проекта
pip install --upgrade pip
pip install --default-timeout=100 -r requirements.txt

# 4. Создание файла переменных окружения из шаблона
cp .env.example .env

# Локальный запуск через Uvicorn
APP_DEMO_TOKEN="local-demo-token" uvicorn src.api:app --host 0.0.0.0 --port 8000
export PYTHONPATH="frontend"

# Проверка работы запущенного сервиса
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Authorization: Bearer local-demo-token" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"USR_0042","item_id":"PROD_001","price":15000.0,"user_age":25,"category":"electronics"}'

```

``` Powershell
# === Windows ===
# 1. Установка Git, Python 3.12 и Docker Desktop
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.12 -e --source winget
winget install --id Docker.DockerDesktop -e --source winget

# После установки перезапустите терминал PowerShell и запустите Docker Desktop из меню «Пуск».
# Проверка версий:
git --version
python --version
docker --version

# 2. Клонирование репозитория и переход в папку проекта
git clone https://github.com
cd ai-system-e-commerce-recommender

# 3. Создание и активация виртуального окружения
python -m venv venv
.\venv\Scripts\Activate.ps1
# (Если PowerShell блокирует запуск скриптов, выполните: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)

# 4. Установка зависимостей проекта
python -m pip install --upgrade pip
pip install --default-timeout=100 -r requirements.txt

# 5. Создание файла переменных окружения из шаблона
Copy-Item .env.example .env

# Локальный запуск через Uvicorn
$env:APP_DEMO_TOKEN="local-demo-token"
uvicorn src.api:app --host 0.0.0.0 --port 8000
$env:PYTHONPATH="frontend"

# Проверка работы запущенного сервиса
$headers = @{ "Authorization" = "Bearer local-demo-token"; "Content-Type" = "application/json" }
$body = '{"user_id":"USR_0042","item_id":"PROD_001","price":15000.0,"user_age":25,"category":"electronics"}'
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/predict" -Method Post -Headers $headers -Body $body

```
### Запуск автотестов (Pytest)
```
# Команда одинакова для Linux и Windows (при активированном venv)
pytest tests/ -v
```

------------------------------------------------------------------------
## Ограничения

-   История хранится в `st.session_state` и теряется при перезапуске
    Streamlit.
-   Локальный HTTP не предназначен для передачи секретов через
    общедоступную сеть; для промышленного использования необходим HTTPS.
-   Ограничитель запросов backend работает локально, в памяти процесса,
    и не является распределённым.
-   Используется baseline-модель `LogisticRegression`, обученная на
    синтетических данных. Вероятности низкие или близкие к 0.5; порог
    0.45 выбран для учебных целей.
-   Автотесты клиента не измеряют реальную скорость модели и не заменяют
    сквозную демонстрацию.

------------------------------------------------------------------------
