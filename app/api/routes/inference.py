from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from app.api.deps import get_inference_service
from app.inference.service import InferenceService
from app.schemas.inference import PredictRequest, PredictResponse, PredictResponseV2, PredictionMetrics

router = APIRouter(tags=["inference"])


def _request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "missing-request-id")


@router.post("/api/v1/predict", response_model=PredictResponse, summary="Run inference via the v1 contract")
@router.post("/predict", response_model=PredictResponse, include_in_schema=False)
async def predict_v1(
    payload: PredictRequest,
    request: Request,
    inference_service: InferenceService = Depends(get_inference_service),
) -> PredictResponse:
    result = await inference_service.predict(payload=payload, request_id=_request_id(request), api_version="v1")
    return PredictResponse(
        request_id=result.request_id,
        api_version=result.api_version,
        model_id=result.model_id,
        model_display_name=result.model_display_name,
        model_version=result.model_version,
        backend=result.backend,
        prediction=result.prediction,
        metrics=PredictionMetrics(latency_ms=result.latency_ms, served_at=result.served_at),
    )


@router.post("/api/v2/predict", response_model=PredictResponseV2, summary="Run inference via the v2 contract")
async def predict_v2(
    payload: PredictRequest,
    request: Request,
    inference_service: InferenceService = Depends(get_inference_service),
) -> PredictResponseV2:
    result = await inference_service.predict(payload=payload, request_id=_request_id(request), api_version="v2")
    return PredictResponseV2(
        request_id=result.request_id,
        api_version=result.api_version,
        model_id=result.model_id,
        model_display_name=result.model_display_name,
        model_version=result.model_version,
        backend=result.backend,
        prediction=result.prediction,
        metrics=PredictionMetrics(latency_ms=result.latency_ms, served_at=result.served_at),
        input_preview=payload.input_text[:80],
        trace={
            "options_applied": payload.options,
            "metadata_received": payload.metadata,
            "deployment_flavor": "local-first",
        },
    )
