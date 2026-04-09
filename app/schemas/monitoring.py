from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class HealthCheck(BaseModel):
    status: Literal["ok", "degraded"]
    detail: str


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    environment: str
    timestamp: datetime
    checks: dict[str, HealthCheck]


class ServiceMetrics(BaseModel):
    started_at: datetime
    uptime_seconds: float


class HttpMetrics(BaseModel):
    total_requests: int
    error_count: int
    avg_latency_ms: float
    status_counts: dict[str, int]
    route_counts: dict[str, int]


class ModelMetric(BaseModel):
    model_id: str
    model_version: str | None = None
    request_count: int
    error_count: int
    avg_latency_ms: float


class InferenceMetrics(BaseModel):
    total_requests: int
    total_errors: int
    model_usage: list[ModelMetric]


class MetricsResponse(BaseModel):
    placeholder: str = (
        "Structured JSON telemetry is exposed here. Replace or augment with Prometheus/OpenTelemetry as needed."
    )
    service: ServiceMetrics
    http: HttpMetrics
    inference: InferenceMetrics


class RecentRequestRecord(BaseModel):
    request_id: str
    requested_at: datetime
    model_id: str
    model_version: str | None = None
    status: Literal["success", "error"]
    latency_ms: float | None = None
    input_text: str
    output: dict[str, Any] | None = None
    error_message: str | None = None


class RecentRequestsResponse(BaseModel):
    items: list[RecentRequestRecord] = Field(default_factory=list)
