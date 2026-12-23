from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Prediction(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    purchase_probability: float | None
    decision: Literal["buy", "not_buy", "manual_check"]
    threshold_used: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def check_score(self):
        x = self.purchase_probability
        if x is not None and not 0 <= x <= 1:
            raise ValueError("Оценка вне диапазона")
        return self


class Metadata(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    model_version: str = Field(min_length=1)
    latency_ms: float = Field(ge=0)
    timestamp_utc: datetime
    source: Literal["ml_model", "fallback_rule"]
    degraded: bool


class ApiResponse(BaseModel):
    trace_id: UUID
    user_id: str = Field(min_length=1)
    prediction: Prediction
    metadata: Metadata

    @model_validator(mode="after")
    def check_consistency(self):
        p, m = self.prediction, self.metadata
        if m.source == "fallback_rule":
            if not m.degraded or p.decision != "manual_check":
                raise ValueError("Несогласованный резервный режим")
            if p.purchase_probability is not None:
                raise ValueError("Резервный контракт не выдает вероятность")
        else:
            if m.degraded or p.purchase_probability is None:
                raise ValueError("Несогласованный результат модели")
            expected = "buy" if p.purchase_probability >= p.threshold_used else "not_buy"
            if p.decision != expected:
                raise ValueError("Решение не соответствует порогу")
        if m.timestamp_utc.tzinfo is None:
            raise ValueError("Время должно содержать часовой пояс")
        return self