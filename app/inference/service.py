from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from time import perf_counter
from typing import Any

from app.config.settings import Settings
from app.exceptions import AppError, BackendNotAvailableError, InferenceExecutionError
from app.inference.local import EchoBackend, KeywordSentimentBackend
from app.inference.ollama import OllamaBackend
from app.monitoring.metrics import MetricsStore
from app.persistence.request_store import RequestStore
from app.registry.loader import ModelRegistry
from app.registry.models import ModelDefinition
from app.schemas.inference import PredictRequest

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class InferenceResult:
    request_id: str
    api_version: str
    model_id: str
    model_display_name: str
    model_version: str
    backend: str
    prediction: dict[str, Any]
    latency_ms: float
    served_at: datetime


class InferenceService:
    def __init__(
        self,
        *,
        settings: Settings,
        registry: ModelRegistry,
        metrics: MetricsStore,
        request_store: RequestStore,
    ) -> None:
        self._settings = settings
        self._registry = registry
        self._metrics = metrics
        self._request_store = request_store
        self._backends = {
            "echo": EchoBackend(),
            "keyword_sentiment": KeywordSentimentBackend(),
            "ollama": OllamaBackend(settings),
        }

    def available_backends(self) -> list[dict[str, str]]:
        return [
            {"backend": "echo", "status": "ready"},
            {"backend": "keyword_sentiment", "status": "ready"},
            {"backend": "ollama", "status": "optional"},
        ]

    async def predict(
        self,
        *,
        payload: PredictRequest,
        request_id: str,
        api_version: str,
    ) -> InferenceResult:
        started = perf_counter()
        served_at = datetime.now(timezone.utc)
        model: ModelDefinition | None = None

        try:
            model = self._registry.get_model(payload.model_id)
            backend = self._backends.get(model.backend)
            if backend is None:
                raise BackendNotAvailableError(f"Backend '{model.backend}' is not registered.")

            prediction = await backend.predict(
                input_text=payload.input_text,
                model=model,
                options=payload.options,
            )
            latency_ms = round((perf_counter() - started) * 1000, 3)

            self._metrics.record_inference(
                model_id=model.id,
                model_version=model.version,
                latency_ms=latency_ms,
                success=True,
            )
            self._request_store.record_success(
                request_id=request_id,
                requested_at=served_at,
                model_id=model.id,
                model_version=model.version,
                latency_ms=latency_ms,
                input_text=payload.input_text,
                output=prediction,
            )

            logger.info(
                "inference_completed",
                extra={
                    "request_id": request_id,
                    "model_id": model.id,
                    "model_version": model.version,
                    "backend": model.backend,
                    "latency_ms": latency_ms,
                },
            )

            return InferenceResult(
                request_id=request_id,
                api_version=api_version,
                model_id=model.id,
                model_display_name=model.display_name,
                model_version=model.version,
                backend=model.backend,
                prediction=prediction,
                latency_ms=latency_ms,
                served_at=served_at,
            )
        except AppError:
            latency_ms = round((perf_counter() - started) * 1000, 3)
            self._record_failure(payload=payload, request_id=request_id, model=model, latency_ms=latency_ms)
            raise
        except Exception as exc:  # pragma: no cover
            latency_ms = round((perf_counter() - started) * 1000, 3)
            self._record_failure(payload=payload, request_id=request_id, model=model, latency_ms=latency_ms)
            raise InferenceExecutionError("Unexpected inference failure.") from exc

    def _record_failure(
        self,
        *,
        payload: PredictRequest,
        request_id: str,
        model: ModelDefinition | None,
        latency_ms: float,
    ) -> None:
        model_id = model.id if model else payload.model_id
        model_version = model.version if model else None
        self._metrics.record_inference(
            model_id=model_id,
            model_version=model_version,
            latency_ms=latency_ms,
            success=False,
        )
        self._request_store.record_error(
            request_id=request_id,
            requested_at=datetime.now(timezone.utc),
            model_id=model_id,
            model_version=model_version,
            latency_ms=latency_ms,
            input_text=payload.input_text,
            error_message="Inference request failed.",
        )
