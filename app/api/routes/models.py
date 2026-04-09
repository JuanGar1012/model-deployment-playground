from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_registry
from app.registry.loader import ModelRegistry
from app.schemas.models import ModelSummary, ModelsResponse

router = APIRouter(tags=["models"])


@router.get("/api/v1/models", response_model=ModelsResponse, summary="List configured models")
@router.get("/models", response_model=ModelsResponse, include_in_schema=False)
async def list_models(
    include_disabled: bool = Query(default=False),
    registry: ModelRegistry = Depends(get_registry),
) -> ModelsResponse:
    models = registry.list_models(include_disabled=include_disabled)
    return ModelsResponse(
        default_model_id=registry.default_model_id(),
        models=[ModelSummary.model_validate(model.model_dump()) for model in models],
    )
