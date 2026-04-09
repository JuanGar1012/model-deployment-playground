from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_metrics, get_request_store
from app.monitoring.metrics import MetricsStore
from app.persistence.request_store import RequestStore
from app.schemas.monitoring import MetricsResponse, RecentRequestRecord, RecentRequestsResponse

router = APIRouter(tags=["monitoring"])


@router.get("/api/v1/metrics", response_model=MetricsResponse, summary="Structured metrics placeholder")
@router.get("/metrics", response_model=MetricsResponse, include_in_schema=False)
async def metrics(metrics_store: MetricsStore = Depends(get_metrics)) -> MetricsResponse:
    snapshot = metrics_store.snapshot()
    return MetricsResponse.model_validate(snapshot)


@router.get("/api/v1/recent-requests", response_model=RecentRequestsResponse, summary="Recent inference request history")
@router.get("/recent-requests", response_model=RecentRequestsResponse, include_in_schema=False)
async def recent_requests(
    limit: int = Query(default=10, ge=1, le=100),
    request_store: RequestStore = Depends(get_request_store),
) -> RecentRequestsResponse:
    rows = request_store.list_recent(limit=limit)
    return RecentRequestsResponse(items=[RecentRequestRecord.model_validate(item) for item in rows])
