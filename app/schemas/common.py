from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    error: str
    message: str
    request_id: str | None = None
    details: list[dict[str, Any]] | None = None


class VersionResponse(BaseModel):
    service: str
    version: str
    commit_sha: str
    environment: str
    api_versions: list[str]
    registry_path: str
    configured_models: int


class RootResponse(BaseModel):
    service: str
    docs_url: str
    api_base: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
