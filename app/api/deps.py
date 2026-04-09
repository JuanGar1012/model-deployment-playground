from fastapi import Request

from app.config.settings import Settings
from app.inference.service import InferenceService
from app.monitoring.metrics import MetricsStore
from app.persistence.request_store import RequestStore
from app.registry.loader import ModelRegistry


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_registry(request: Request) -> ModelRegistry:
    return request.app.state.registry


def get_metrics(request: Request) -> MetricsStore:
    return request.app.state.metrics


def get_request_store(request: Request) -> RequestStore:
    return request.app.state.request_store


def get_inference_service(request: Request) -> InferenceService:
    return request.app.state.inference_service
