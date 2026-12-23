import math
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from time import perf_counter
from uuid import uuid4
from fastapi import FastAPI, Depends, HTTPException, Security

from .schemas import EcommerceInput, PredictionOutput
from .security import Client, require_predict
from .limiter import MemoryRateLimiter
from .model_adapter import ModelAdapter
from .logger import get_json_logger

logger = get_json_logger("ecommerce_api")

<<<<<<< HEAD
=======
# Учебный порог: выбран так, чтобы демонстрировать оба класса решений
# (buy при probability >= 0.45, иначе not_buy).
THRESHOLD = 0.45

>>>>>>> origin/lab7-rest-api

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = None
    app.state.limiter = MemoryRateLimiter(limit=60)
    try:
        app.state.model = ModelAdapter()
    except Exception as exc:
        logger.error(f"Не удалось загрузить модель: {exc}")
    yield


def get_model():
    return app.state.model


def get_limiter():
    return app.state.limiter


def admitted_client(
    client: Client = Security(require_predict),
    limiter: MemoryRateLimiter = Depends(get_limiter),
):
    limiter.check(client.client_id)
    return client


app = FastAPI(
    title="E-Commerce Inference API",
    version="1.0.0",
    description="Учебный сервис оценки вероятности покупки товара",
    lifespan=lifespan,
)


@app.get("/health", tags=["Monitoring"])
def health():
    return {"status": "ok"}


@app.get("/ready", tags=["Monitoring"])
def ready():
    if app.state.model is None:
        raise HTTPException(503, "Модель не готова")
    return {"status": "ready", "model_loaded": True}


@app.post(
    "/api/v1/predict",
    tags=["Inference"],
    response_model=PredictionOutput,
    responses={
        401: {"description": "Нет доступа"},
        403: {"description": "Действие запрещено"},
        422: {"description": "Ошибка валидации входных данных"},
        429: {"description": "Превышена квота"},
        503: {"description": "Модель недоступна"},
    },
)
def predict(
    req: EcommerceInput,
    client: Client = Depends(admitted_client),
    model=Depends(get_model),
):
    trace_id = str(uuid4())
    started = perf_counter()

    # Резервный режим: модель не загружена
    if model is None:
        logger.warning(
            "Модель недоступна, используется fallback",
            extra={"extra_data": {"trace_id": trace_id, "source": "fallback_rule"}},
        )
        return {
            "trace_id": trace_id,
            "user_id": req.user_id,
            "prediction": {
                "purchase_probability": None,
                "decision": "manual_check",
<<<<<<< HEAD
                "threshold_used": 0.70,
=======
                "threshold_used": THRESHOLD,
>>>>>>> origin/lab7-rest-api
            },
            "metadata": {
                "model_version": "fallback-v1",
                "latency_ms": 0.0,
                "timestamp_utc": datetime.now(timezone.utc),
                "source": "fallback_rule",
                "degraded": True,
            },
        }

    try:
        probability = float(model.predict_probability(req))
        if not math.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError("Некорректный результат модели")
    except Exception as exc:
        logger.error(
            f"Ошибка инференса: {exc}",
            extra={"extra_data": {"trace_id": trace_id}},
        )
        raise HTTPException(
            503, {"message": "Оценка недоступна", "trace_id": trace_id}
        )

    elapsed = (perf_counter() - started) * 1000
<<<<<<< HEAD
    decision = "buy" if probability >= 0.70 else "not_buy"
=======
    decision = "buy" if probability >= THRESHOLD else "not_buy"
>>>>>>> origin/lab7-rest-api

    logger.info(
        "Успешный прогноз",
        extra={
            "extra_data": {
                "trace_id": trace_id,
                "user_id": req.user_id,
                "purchase_probability": round(probability, 4),
                "decision": decision,
                "latency_ms": round(elapsed, 2),
            }
        },
    )

    return {
        "trace_id": trace_id,
        "user_id": req.user_id,
        "prediction": {
            "purchase_probability": round(probability, 4),
            "decision": decision,
<<<<<<< HEAD
            "threshold_used": 0.70,
=======
            "threshold_used": THRESHOLD,
>>>>>>> origin/lab7-rest-api
        },
        "metadata": {
            "model_version": model.version,
            "latency_ms": round(elapsed, 2),
            "timestamp_utc": datetime.now(timezone.utc),
            "source": "ml_model",
            "degraded": False,
        },
    }