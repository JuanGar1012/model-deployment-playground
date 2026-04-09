from __future__ import annotations

import httpx

from app.config.settings import Settings
from app.exceptions import BackendNotAvailableError, InferenceExecutionError
from app.inference.base import InferenceBackend
from app.registry.models import ModelDefinition


class OllamaBackend(InferenceBackend):
    name = "ollama"

    def __init__(self, settings: Settings):
        self._settings = settings

    async def predict(
        self,
        *,
        input_text: str,
        model: ModelDefinition,
        options: dict[str, object],
    ) -> dict[str, object]:
        model_name = model.parameters.get("model_name")
        if not model_name:
            raise BackendNotAvailableError("Ollama model_name is missing from the model registry config.")

        system_prompt = model.parameters.get("system_prompt")
        prompt = input_text if not system_prompt else f"{system_prompt}\n\nUser:\n{input_text}"
        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False,
            "options": options,
        }

        try:
            async with httpx.AsyncClient(timeout=self._settings.ollama_timeout_seconds) as client:
                response = await client.post(f"{self._settings.ollama_base_url}/api/generate", json=payload)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise BackendNotAvailableError(
                f"Ollama backend is unavailable at {self._settings.ollama_base_url}."
            ) from exc

        data = response.json()
        generated_text = data.get("response")
        if not generated_text:
            raise InferenceExecutionError("Ollama returned an empty response payload.")

        return {
            "task": "generation",
            "output_text": generated_text,
            "model_name": model_name,
            "prompt_eval_count": data.get("prompt_eval_count"),
            "eval_count": data.get("eval_count"),
        }
