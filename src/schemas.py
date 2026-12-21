from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class EcommerceInput(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    user_id: str = Field(min_length=1, max_length=64, description="ID пользователя")
    item_id: str = Field(min_length=1, max_length=64, description="ID товара")
    price: float = Field(ge=0, le=1_000_000, description="Цена товара")
    user_age: int = Field(ge=14, le=100, description="Возраст пользователя")
    category: Literal["electronics", "accessory", "gaming", "audio"] = Field(
        description="Категория товара"
    )


class Prediction(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    purchase_probability: float | None = Field(default=None, ge=0, le=1)
    decision: Literal["buy", "not_buy", "manual_check"]
    threshold_used: float = Field(ge=0, le=1)


class Metadata(BaseModel):
    model_version: str
    latency_ms: float = Field(ge=0)
    timestamp_utc: datetime
    source: Literal["ml_model", "fallback_rule"]
    degraded: bool


class PredictionOutput(BaseModel):
    trace_id: UUID
    user_id: str
    prediction: Prediction
    metadata: Metadata