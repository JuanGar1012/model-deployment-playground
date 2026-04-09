from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Model Deployment Playground"
    environment: str = "development"
    app_version: str = "0.1.0"
    commit_sha: str = "local"
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "INFO"
    api_prefix: str = "/api"
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
        ]
    )
    model_registry_path: Path = PROJECT_ROOT / "config" / "models.yaml"
    database_path: Path = PROJECT_ROOT / "data" / "playground.db"
    default_request_history_limit: int = 20
    ollama_base_url: str = "http://host.docker.internal:11434"
    ollama_timeout_seconds: float = 15.0

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value
        if value.startswith("["):
            return json.loads(value)
        return [item.strip() for item in value.split(",") if item.strip()]

    def resolve_path(self, raw_path: Path) -> Path:
        return raw_path if raw_path.is_absolute() else PROJECT_ROOT / raw_path

    @property
    def resolved_model_registry_path(self) -> Path:
        return self.resolve_path(self.model_registry_path)

    @property
    def resolved_database_path(self) -> Path:
        return self.resolve_path(self.database_path)


@lru_cache
def get_settings() -> Settings:
    return Settings()
