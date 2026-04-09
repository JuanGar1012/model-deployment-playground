from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from app.api.deps import get_inference_service, get_registry, get_request_store, get_settings
from app.config.settings import Settings
from app.inference.service import InferenceService
from app.persistence.request_store import RequestStore
from app.registry.loader import ModelRegistry
from app.schemas.common import RootResponse, VersionResponse
from app.schemas.monitoring import HealthCheck, HealthResponse

router = APIRouter(tags=["operations"])


@router.get("/", response_model=RootResponse, summary="Service entrypoint")
async def root(settings: Settings = Depends(get_settings)) -> RootResponse:
    return RootResponse(service=settings.app_name, docs_url="/docs", api_base=settings.api_prefix)


@router.get("/api/v1/health", response_model=HealthResponse, summary="Liveness and readiness probe")
@router.get("/health", response_model=HealthResponse, include_in_schema=False)
async def health(
    settings: Settings = Depends(get_settings),
    registry: ModelRegistry = Depends(get_registry),
    request_store: RequestStore = Depends(get_request_store),
    inference_service: InferenceService = Depends(get_inference_service),
) -> HealthResponse:
    database_ok = request_store.ping()
    model_count = len(registry.list_models(include_disabled=False))
    health_status = "ok" if database_ok and model_count > 0 else "degraded"

    return HealthResponse(
        status=health_status,
        service=settings.app_name,
        environment=settings.environment,
        timestamp=datetime.now(timezone.utc),
        checks={
            "registry": HealthCheck(status="ok" if model_count > 0 else "degraded", detail=f"{model_count} enabled models loaded"),
            "database": HealthCheck(status="ok" if database_ok else "degraded", detail="SQLite request store reachable"),
            "backends": HealthCheck(
                status="ok",
                detail=", ".join(
                    f"{item['backend']}:{item['status']}" for item in inference_service.available_backends()
                ),
            ),
        },
    )


@router.get("/api/v1/version", response_model=VersionResponse, summary="Application version metadata")
@router.get("/version", response_model=VersionResponse, include_in_schema=False)
async def version(
    settings: Settings = Depends(get_settings),
    registry: ModelRegistry = Depends(get_registry),
) -> VersionResponse:
    return VersionResponse(
        service=settings.app_name,
        version=settings.app_version,
        commit_sha=settings.commit_sha,
        environment=settings.environment,
        api_versions=["v1", "v2"],
        registry_path=str(registry.config_path),
        configured_models=len(registry.list_models(include_disabled=True)),
    )
