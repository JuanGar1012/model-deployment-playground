from __future__ import annotations

from pathlib import Path

import yaml

from app.exceptions import ConfigurationError, ModelNotFoundError
from app.registry.models import ModelDefinition


class ModelRegistry:
    def __init__(self, config_path: Path):
        self._config_path = config_path
        self._models: dict[str, ModelDefinition] = {}
        self.reload()

    @property
    def config_path(self) -> Path:
        return self._config_path

    def reload(self) -> None:
        if not self._config_path.exists():
            raise ConfigurationError(f"Model registry file not found: {self._config_path}")

        with self._config_path.open("r", encoding="utf-8") as handle:
            raw_config = yaml.safe_load(handle) or {}

        raw_models = raw_config.get("models")
        if not isinstance(raw_models, list) or not raw_models:
            raise ConfigurationError("Model registry must define a non-empty 'models' list.")

        models = [ModelDefinition.model_validate(item) for item in raw_models]
        self._models = {model.id: model for model in models}

    def list_models(self, include_disabled: bool = False) -> list[ModelDefinition]:
        models = list(self._models.values())
        if include_disabled:
            return models
        return [model for model in models if model.enabled]

    def get_model(self, model_id: str) -> ModelDefinition:
        model = self._models.get(model_id)
        if model is None or not model.enabled:
            raise ModelNotFoundError(f"Model '{model_id}' is not available.")
        return model

    def default_model_id(self) -> str | None:
        for model in self._models.values():
            if model.default and model.enabled:
                return model.id
        first_enabled = self.list_models()
        return first_enabled[0].id if first_enabled else None
