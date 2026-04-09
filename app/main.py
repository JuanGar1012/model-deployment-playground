from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.error_handlers import install_exception_handlers
from app.api.routes.health import router as health_router
from app.api.routes.inference import router as inference_router
from app.api.routes.models import router as models_router
from app.api.routes.monitoring import router as monitoring_router
from app.config.logging import configure_logging
from app.config.settings import Settings, get_settings
from app.inference.service import InferenceService
from app.monitoring.metrics import MetricsStore
from app.monitoring.middleware import register_observability_middleware
from app.persistence.request_store import RequestStore
from app.registry.loader import ModelRegistry

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    active_settings = settings or get_settings()
    configure_logging(active_settings.log_level)

    registry = ModelRegistry(active_settings.resolved_model_registry_path)
    metrics = MetricsStore()
    request_store = RequestStore(active_settings.resolved_database_path)
    inference_service = InferenceService(
        settings=active_settings,
        registry=registry,
        metrics=metrics,
        request_store=request_store,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        logger.info(
            "application_starting",
            extra={
                "service": active_settings.app_name,
                "environment": active_settings.environment,
                "version": active_settings.app_version,
            },
        )
        yield
        logger.info("application_stopping", extra={"service": active_settings.app_name})

    app = FastAPI(
        title=active_settings.app_name,
        version=active_settings.app_version,
        docs_url="/docs",
        redoc_url=None,
        lifespan=lifespan,
    )

    app.state.settings = active_settings
    app.state.registry = registry
    app.state.metrics = metrics
    app.state.request_store = request_store
    app.state.inference_service = inference_service

    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_observability_middleware(app, metrics)
    install_exception_handlers(app)

    app.include_router(health_router)
    app.include_router(models_router)
    app.include_router(inference_router)
    app.include_router(monitoring_router)

    return app


app = create_app()
