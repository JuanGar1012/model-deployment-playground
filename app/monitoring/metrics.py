from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from threading import Lock


class MetricsStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._started_at = datetime.now(timezone.utc)
        self._http_total = 0
        self._http_errors = 0
        self._http_latency_total = 0.0
        self._status_counts: Counter[str] = Counter()
        self._route_counts: Counter[str] = Counter()
        self._inference_total = 0
        self._inference_errors = 0
        self._model_counts: Counter[str] = Counter()
        self._model_errors: Counter[str] = Counter()
        self._model_versions: dict[str, str | None] = {}
        self._model_latency_totals: defaultdict[str, float] = defaultdict(float)

    def record_http_request(self, *, path: str, status_code: int, latency_ms: float) -> None:
        with self._lock:
            self._http_total += 1
            if status_code >= 400:
                self._http_errors += 1
            self._http_latency_total += latency_ms
            self._status_counts[str(status_code)] += 1
            self._route_counts[path] += 1

    def record_inference(
        self,
        *,
        model_id: str,
        model_version: str | None,
        latency_ms: float,
        success: bool,
    ) -> None:
        with self._lock:
            self._inference_total += 1
            self._model_counts[model_id] += 1
            self._model_versions[model_id] = model_version
            self._model_latency_totals[model_id] += latency_ms
            if not success:
                self._inference_errors += 1
                self._model_errors[model_id] += 1

    def snapshot(self) -> dict:
        with self._lock:
            model_usage = []
            for model_id, request_count in self._model_counts.items():
                latency_total = self._model_latency_totals[model_id]
                model_usage.append(
                    {
                        "model_id": model_id,
                        "model_version": self._model_versions.get(model_id),
                        "request_count": request_count,
                        "error_count": self._model_errors.get(model_id, 0),
                        "avg_latency_ms": round(latency_total / request_count, 3) if request_count else 0.0,
                    }
                )

            avg_http_latency = round(self._http_latency_total / self._http_total, 3) if self._http_total else 0.0
            uptime = (datetime.now(timezone.utc) - self._started_at).total_seconds()
            return {
                "service": {
                    "started_at": self._started_at,
                    "uptime_seconds": round(uptime, 3),
                },
                "http": {
                    "total_requests": self._http_total,
                    "error_count": self._http_errors,
                    "avg_latency_ms": avg_http_latency,
                    "status_counts": dict(self._status_counts),
                    "route_counts": dict(self._route_counts),
                },
                "inference": {
                    "total_requests": self._inference_total,
                    "total_errors": self._inference_errors,
                    "model_usage": model_usage,
                },
            }
