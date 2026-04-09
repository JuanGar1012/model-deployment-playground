from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    model_id: str = Field(
        ...,
        min_length=2,
        max_length=64,
        pattern=r"^[a-z0-9][a-z0-9._-]+$",
    )
    input_text: str = Field(..., min_length=1, max_length=4000)
    options: dict[str, Any] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)


class PredictionMetrics(BaseModel):
    latency_ms: float = Field(..., ge=0)
    served_at: datetime


class PredictResponse(BaseModel):
    request_id: str
    api_version: str
    model_id: str
    model_display_name: str
    model_version: str
    backend: str
    prediction: dict[str, Any]
    metrics: PredictionMetrics


class PredictResponseV2(PredictResponse):
    input_preview: str
    trace: dict[str, Any]
