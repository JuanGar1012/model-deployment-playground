from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config.settings import Settings
from app.main import create_app


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    settings = Settings(
        database_path=tmp_path / "test-playground.db",
        model_registry_path=Path("config/models.yaml"),
    )
    app = create_app(settings)
    return TestClient(app)
