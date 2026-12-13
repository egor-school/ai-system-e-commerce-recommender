from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from app.schemas import ModelUnavailableError, PredictionRequest, PredictionResult
from app.service import RecommendationService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.service = RecommendationService()
    yield


app = FastAPI(
    title="Ecommerce Recommendation Service",
    version="v1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_version": app.state.service.model_version,
    }


@app.post("/predict", response_model=PredictionResult)
def predict(req: PredictionRequest):
    try:
        return app.state.service.recommend(req)
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Ошибка инференса") from exc
