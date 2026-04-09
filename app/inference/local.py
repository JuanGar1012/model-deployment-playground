from __future__ import annotations

from app.inference.base import InferenceBackend
from app.registry.models import ModelDefinition


class EchoBackend(InferenceBackend):
    name = "echo"

    async def predict(
        self,
        *,
        input_text: str,
        model: ModelDefinition,
        options: dict[str, object],
    ) -> dict[str, object]:
        transform = str(options.get("transform") or model.parameters.get("transform") or "identity").lower()

        if transform == "uppercase":
            output_text = input_text.upper()
        elif transform == "lowercase":
            output_text = input_text.lower()
        elif transform == "reverse":
            output_text = input_text[::-1]
        else:
            output_text = input_text

        return {
            "task": "echo",
            "transform": transform,
            "output_text": output_text,
            "token_estimate": len(input_text.split()),
        }


class KeywordSentimentBackend(InferenceBackend):
    name = "keyword_sentiment"

    async def predict(
        self,
        *,
        input_text: str,
        model: ModelDefinition,
        options: dict[str, object],
    ) -> dict[str, object]:
        del options
        tokens = [token.strip(".,!?;:").lower() for token in input_text.split()]
        positive_words = set(model.parameters.get("positive_words", []))
        negative_words = set(model.parameters.get("negative_words", []))

        positive_hits = sorted({token for token in tokens if token in positive_words})
        negative_hits = sorted({token for token in tokens if token in negative_words})
        score = len(positive_hits) - len(negative_hits)

        if score > 0:
            label = "positive"
        elif score < 0:
            label = "negative"
        else:
            label = "neutral"

        confidence = min(0.99, 0.5 + (abs(score) * 0.15))

        return {
            "task": "classification",
            "label": label,
            "confidence": round(confidence, 3),
            "score": score,
            "matched_keywords": {
                "positive": positive_hits,
                "negative": negative_hits,
            },
        }
