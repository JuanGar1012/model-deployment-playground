from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


BackendType = Literal["echo", "keyword_sentiment", "ollama"]


class ModelDefinition(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9][a-z0-9._-]+$")
    display_name: str
    backend: BackendType
    version: str
    description: str
    tags: list[str] = Field(default_factory=list)
    enabled: bool = True
    default: bool = False
    parameters: dict[str, Any] = Field(default_factory=dict)
