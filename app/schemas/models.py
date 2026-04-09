from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ModelSummary(BaseModel):
    id: str
    display_name: str
    backend: str
    version: str
    description: str
    tags: list[str] = Field(default_factory=list)
    enabled: bool
    default: bool
    parameters: dict[str, Any] = Field(default_factory=dict)


class ModelsResponse(BaseModel):
    default_model_id: str | None = None
    models: list[ModelSummary]
