from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.registry.models import ModelDefinition


class InferenceBackend(ABC):
    name: str

    @abstractmethod
    async def predict(
        self,
        *,
        input_text: str,
        model: ModelDefinition,
        options: dict[str, Any],
    ) -> dict[str, Any]:
        raise NotImplementedError
