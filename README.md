## Лабораторная работа № 4 — Data Pipeline (E-Commerce)

## Описание
Воспроизводимый конвейер подготовки данных с использованием DVC, Pandera и MLflow.

## Запуск
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Запуск пайплайна
dvc repro

# Просмотр экспериментов
mlflow ui
